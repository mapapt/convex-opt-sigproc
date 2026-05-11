import ismrmrd
import ismrmrd.xsd
import numpy as np
import matplotlib.pyplot as plt
from pprint import pprint
from numpy.fft import fftshift, ifftshift, ifftn
import sigpy.mri as mri
import json

def main1():
    # Load file
    filename = './data/fd28ac5d-ed5a-462f-9064-0a5a13d76291.h5'
    print(f'Loading file: {filename}')

    dset = ismrmrd.Dataset(filename, 'dataset', create_if_needed=False)

    def parse_header(dset):
        info = dict()

        #print(dset.read_xml_header()); assert False

        header = ismrmrd.xsd.CreateFromDocument(dset.read_xml_header())
        #print("Header: ", header); assert False

        # Matrix size
        enc = header.encoding[0]
        #print("Encoding: ", enc); assert False
        info['size_x'] = enc.encodedSpace.matrixSize.x
        info['size_y'] = enc.encodedSpace.matrixSize.y
        info['size_z'] = enc.encodedSpace.matrixSize.z

        # Chop parameters
        info['chop_x'] = 0
        info['chop_y'] = 0
        info['chop_z'] = 0
        for param in header.userParameters.userParameterLong:
            if param.name == 'ChopX':
                info['chop_x'] = param.value
            if param.name == 'ChopY':
                info['chop_y'] = param.value
            if param.name == 'ChopZ':
                info['chop_z'] = param.value

        # Number of coils
        info['ncoils'] = header.acquisitionSystemInformation.receiverChannels
        info['nslice'] = 1 if not enc.encodingLimits.slice else enc.encodingLimits.slice.maximum + 1
        info['nphase'] = 1 if not enc.encodingLimits.phase else enc.encodingLimits.phase.maximum + 1

        return info

    info = parse_header(dset)
    print('Parsed header information:')
    pprint(info)

    def parse_kspace(dset, info, *, of_slice = 0, of_phase = 0):
        kspace = np.zeros((info['ncoils'], info['size_z'], info['size_y'], info['size_x']), dtype=np.complex64)

        for acqnum in range(dset.number_of_acquisitions()):
            acq = dset.read_acquisition(acqnum)

            if acq.isFlagSet(ismrmrd.ACQ_IS_NOISE_MEASUREMENT):
                print("Found noise scan at acq ", acqnum)
                continue
            if acq.idx.slice != of_slice or acq.idx.phase != of_phase:
                continue

            kz = acq.idx.kspace_encode_step_2
            ky = acq.idx.kspace_encode_step_1
            if np.any(kspace[:, kz, ky, :]):
                print(f'Duplicate k-space location found at acq {acqnum}: kz={kz}, ky={ky}')
                continue

            kspace[:, kz, ky, :] = acq.data

        return kspace

    print('Parsing k-space data...')
    ksp_czyx = parse_kspace(dset, info)

    if False:
        samp_zyx = np.sum(ksp_czyx, axis=0)
        print(samp_zyx.shape)
        samp_zy = np.where(samp_zyx[:,:,info['size_x']//2] != 0, 1, 0)
        plt.imshow(samp_zy)
        plt.show()
        samp_zx = np.where(samp_zyx[:,info['size_y']//2,:] != 0, 1, 0)
        plt.imshow(samp_zx)
        plt.show()
        samp_yx = np.where(samp_zyx[info['size_z']//2,:,:] != 0, 1, 0)
        plt.imshow(samp_yx)
        plt.show()

    np.savez('data/ksp_czyx.npz', ksp_czyx=ksp_czyx)
    with open('data/info.json', 'w') as f:
        json.dump(info, f, indent=4)

def main2():
    data = np.load('data/ksp_czyx.npz')
    ksp_czyx = data['ksp_czyx']
    with open('data/info.json', 'r') as f:
        info = json.load(f)

    # Inverse FFT along x
    ksp_czy_x = ifftn(ifftshift(ksp_czyx, axes=[3]), axes=[3], norm='ortho')
    if info['chop_x'] == 1:
        # chop along x
        ksp_czy_x = np.roll(ksp_czy_x, shift=ksp_czy_x.shape[3]//2, axis=3)

    ksp_czy = ksp_czy_x[:, :, :, ksp_czy_x.shape[3]//2]

    # Inverse FFT along y and z
    ksp_c_zy = ifftn(ifftshift(ksp_czy, axes=[1, 2]), axes=[1, 2], norm='ortho')
    if info['chop_y'] == 1:
        # chop along y
        ksp_c_zy = np.roll(ksp_c_zy, shift=ksp_czy_x.shape[2]//2, axis=2)
    if info['chop_z'] == 1:
        # chop along z
        ksp_c_zy = np.roll(ksp_c_zy, shift=ksp_czy_x.shape[1]//2, axis=1)

    if False:
        # Visualize coil images
        for ksp_zy in ksp_c_zy:
            plt.imshow(np.abs(ksp_zy).T, cmap='gray')
            plt.show()

    if True:
        # Visualize sum-of-squares image across coils
        ksp_zy = np.sqrt(np.sum(np.abs(ksp_c_zy) ** 2, 0))
        plt.imshow(ksp_zy.T, cmap='gray')
        plt.show()

def main3():
    data = np.load('data/ksp_czyx.npz')
    ksp_czyx = data['ksp_czyx']
    with open('data/info.json', 'r') as f:
        info = json.load(f)

    # Inverse FFT along x
    ksp_czy_x = ifftn(ifftshift(ksp_czyx, axes=[3]), axes=[3], norm='ortho')
    if info['chop_x'] == 1:
        # chop along x
        ksp_czy_x = np.roll(ksp_czy_x, shift=ksp_czy_x.shape[3]//2, axis=3)

    ksp_czy = ksp_czy_x[:, :, :, ksp_czy_x.shape[3]//2]

    s_czy = mri.app.EspiritCalib(ksp_czy).run()

    if True:
        # Visualize coil images
        for s_zy in s_czy:
            ims = np.abs(s_zy).T
            if info['chop_y'] == 1:
                # chop along y
                ims = np.roll(ims, shift=ims.shape[1]//2, axis=1)
            if info['chop_z'] == 1:
                # chop along z
                ims = np.roll(ims, shift=ims.shape[0]//2, axis=0)
            plt.imshow(ims, cmap='gray')
            plt.show()

def main4():
    data = np.load('data/ksp_czyx.npz')
    ksp_czyx = data['ksp_czyx']
    with open('data/info.json', 'r') as f:
        info = json.load(f)

    s_czyx = mri.app.EspiritCalib(ksp_czyx).run()

    if True:
        # Visualize coil images
        for s_zyx in s_czyx:
            ims = np.abs(s_zyx[:,:,0]).T
            if info['chop_y'] == 1:
                # chop along y
                ims = np.roll(ims, shift=ims.shape[1]//2, axis=1)
            if info['chop_z'] == 1:
                # chop along z
                ims = np.roll(ims, shift=ims.shape[0]//2, axis=0)
            plt.imshow(ims, cmap='gray')
            plt.show()

if __name__ == '__main__':
    #main1()
    #main2()
    main3()  # TODO: coilごとにL1正則化して二乗和、Sを使って全coilでL1正則化
    #main4()
