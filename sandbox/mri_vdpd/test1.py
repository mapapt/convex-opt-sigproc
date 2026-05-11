# coding: utf-8

import os
import ismrmrd
import ismrmrd.xsd
import numpy as np
import matplotlib.pyplot as plt

from ismrmrdtools import show, transform

# Load file
filename = 'data/fd28ac5d-ed5a-462f-9064-0a5a13d76291.h5'
if not os.path.isfile(filename):
    print("%s is not a valid file" % filename)
    raise SystemExit
dset = ismrmrd.Dataset(filename, 'dataset', create_if_needed=False)

header = ismrmrd.xsd.CreateFromDocument(dset.read_xml_header())
#print("Header: ", header)
enc = header.encoding[0]
#print("Encoding: ", enc)

# Matrix size
eNx = enc.encodedSpace.matrixSize.x
eNy = enc.encodedSpace.matrixSize.y
eNz = enc.encodedSpace.matrixSize.z
rNx = enc.reconSpace.matrixSize.x
rNy = enc.reconSpace.matrixSize.y
rNz = enc.reconSpace.matrixSize.z
print("Encoded matrix size: ", eNx, eNy, eNz)
print("Reconstruction matrix size: ", rNx, rNy, rNz)
if True:
    rNx = eNx
    rNy = eNy
    rNz = eNz

def get_chop_parameters(xml_config):
    """
    ISMRMRDヘッダからChopX, Y, Zの値を抽出する
    :param xml_config: ismrmrd.Dataset.header (XML文字列)
    :return: dict {'ChopX': value, 'ChopY': value, 'ChopZ': value}
    """
    import xml.etree.ElementTree as ET

    # 名前空間の定義 (ISMRMRDのXML形式に対応)
    ns = {'ismrmrd': 'http://www.ismrm.org/ISMRMRD'}
    
    # 文字列の場合はパース
    if isinstance(xml_config, str):
        root = ET.fromstring(xml_config)
    else:
        root = ET.fromstring(xml_config.toXML())

    chop_values = {'ChopX': 0, 'ChopY': 0, 'ChopZ': 0}

    # userParameterLong の中から特定の名前を探す
    for param in root.findall('.//ismrmrd:userParameterLong', ns):
        name = param.find('ismrmrd:name', ns).text
        value = int(param.find('ismrmrd:value', ns).text)
        
        if name in chop_values:
            chop_values[name] = value

    return chop_values

# 使用例:
# header = dataset.header  # ismrmrd-pythonのDatasetオブジェクトから取得した場合
chops = get_chop_parameters(header)
chop_axes = []
if chops['ChopZ'] == 1:
    chop_axes.append(1)
if chops['ChopY'] == 1:
    chop_axes.append(2)
if chops['ChopX'] == 1:
    chop_axes.append(3)
print("chop_axes:", chop_axes)  # [1, 2, 3]

# Field of View
eFOVx = enc.encodedSpace.fieldOfView_mm.x
eFOVy = enc.encodedSpace.fieldOfView_mm.y
eFOVz = enc.encodedSpace.fieldOfView_mm.z
rFOVx = enc.reconSpace.fieldOfView_mm.x
rFOVy = enc.reconSpace.fieldOfView_mm.y
rFOVz = enc.reconSpace.fieldOfView_mm.z

# Number of Slices, Reps, Contrasts, etc.
ncoils = header.acquisitionSystemInformation.receiverChannels
if enc.encodingLimits.slice != None:
    nslices = enc.encodingLimits.slice.maximum + 1
else:
    nslices = 1

if enc.encodingLimits.repetition != None:
    nreps = enc.encodingLimits.repetition.maximum + 1
else:
    nreps = 1

if enc.encodingLimits.contrast != None:
    ncontrasts = enc.encodingLimits.contrast.maximum + 1
else:
    ncontrasts = 1

# TODO loop through the acquisitions looking for noise scans
firstacq=0
for acqnum in range(dset.number_of_acquisitions()):
    acq = dset.read_acquisition(acqnum)
    
    # TODO: Currently ignoring noise scans
    if acq.isFlagSet(ismrmrd.ACQ_IS_NOISE_MEASUREMENT):
        print("Found noise scan at acq ", acqnum)
        continue
    else:
        firstacq = acqnum
        print("Imaging acquisition starts acq ", acqnum)
        break


# Initialiaze a storage array
all_data = np.zeros((nreps, ncontrasts, nslices, ncoils, eNz, eNy, rNx), dtype=np.complex64)

# Loop through the rest of the acquisitions and stuff
for acqnum in range(firstacq,dset.number_of_acquisitions()):
    acq = dset.read_acquisition(acqnum)

    # TODO: this is where we would apply noise pre-whitening

    # Remove oversampling if needed
    if eNx != rNx:
        xline = transform.transform_kspace_to_image(acq.data, [1])
        x0 = (eNx - rNx) // 2
        x1 = (eNx - rNx) // 2 + rNx
        xline = xline[:,x0:x1]
        acq.resize(rNx,acq.active_channels,acq.trajectory_dimensions)
        acq.center_sample = rNx//2
        # need to use the [:] notation here to fill the data
        #acq.data[:] = transform.transform_image_to_kspace(xline, [1])
        #print(rNx, acq.active_channels, acq.trajectory_dimensions)
        tmp = transform.transform_image_to_kspace(xline, [1]); acq.data[:tmp.shape[0], :tmp.shape[1]] = tmp
  
    # Stuff into the buffer
    rep = acq.idx.repetition
    contrast = acq.idx.contrast
    slice = acq.idx.slice
    y = acq.idx.kspace_encode_step_1
    z = acq.idx.kspace_encode_step_2
    #z = (acq.idx.kspace_encode_step_2 + eNz//2) % eNz
    all_data[rep, contrast, slice, :, z, y, :] = acq.data
    #print(f"acq.data shape: {acq.data.shape}, y: {y}, z: {z}")
    #print(f"slice: {slice}, contrast: {contrast}, rep: {rep}")

def kspace_to_image(k, dim=None, chop=None, img_shape=None):
    """ Computes the Fourier transform from k-space to image space
    along a given or all dimensions

    :param k: k-space data
    :param dim: vector of dimensions to transform
    :param img_shape: desired shape of output image
    :returns: data in image space (along transformed dimensions)
    """
    from numpy.fft import fftshift, ifftshift, fftn, ifftn

    if not dim:
        dim = range(k.ndim)

    #img = fftshift(ifftn(ifftshift(k, axes=dim), s=img_shape, axes=dim), axes=dim)
    #img = fftshift(ifftn(ifftshift(k, axes=[1,2,3]), s=img_shape, axes=dim), axes=[2,3])
    #img = ifftn(ifftshift(k, axes=[1,2,3]), s=img_shape, axes=dim)
    #img = ifftn(k, s=img_shape, axes=dim)
    img = fftshift(ifftn(ifftshift(k, axes=dim), s=img_shape, axes=dim), axes=chop)
    img *= np.sqrt(np.prod(np.take(img.shape, dim)))
    return img

# Reconstruct images
images = np.zeros((nreps, ncontrasts, nslices, eNz, eNy, rNx), dtype=np.float32)
for rep in range(nreps):
    for contrast in range(ncontrasts):
        for slice in range(nslices):
            # FFT
            if eNz>1:
                #3D
                #im = transform.transform_kspace_to_image(all_data[rep,contrast,slice,:,:,:,:], [1,2,3])
                #im = np.roll(im, shift=im.shape[1]//2, axis=1)

                im = kspace_to_image(all_data[rep,contrast,slice,:,:,:,:],
                                     [1,2,3],  # z/y/x
                                     chop_axes)  # y/x
            else:
                #2D
                im = transform.transform_kspace_to_image(all_data[rep,contrast,slice,:,0,:,:], [1,2])

            # Sum of squares
            im = np.sqrt(np.sum(np.abs(im) ** 2, 0))
            
            # Stuff into the output
            if eNz>1:
                #3D
                images[rep,contrast,slice,:,:,:] = im
            else:
                #2D
                images[rep,contrast,slice,0,:,:] = im

# Show an image
print("Image shape: ", images.shape)
#show.imshow(np.squeeze(images[0,0,0,:,:,:]))
if False:
    plt.imshow(np.squeeze(images[0,0,0, eNz//2,:,:]).T, cmap='gray')
    plt.xlabel('y')
    plt.ylabel('x')
    plt.show()
if False:
    plt.imshow(np.squeeze(images[0,0,0, :,eNy//2,:]).T, cmap='gray')
    plt.xlabel('z')
    plt.ylabel('x')
    plt.show()
if True:
    plt.imshow(np.squeeze(images[0,0,0, :,:,eNx//2]).T, cmap='gray')
    plt.xlabel('z')
    plt.ylabel('y')
    plt.show()
if False:
    import napari

    data = np.squeeze(images[0,0,0, :,:,:])

    # data_mag は (208, 320, 274) のように
    # 最初の次元をスライス方向に並べ替えておくと使いやすいです
    data_view = np.transpose(np.abs(data), (2, 0, 1))

    viewer = napari.Viewer()
    viewer.add_image(data_view, name='MRI Scan', colormap='gray')
    napari.run()
