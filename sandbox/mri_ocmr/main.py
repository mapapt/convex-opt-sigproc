# import required library
import numpy as np
import matplotlib.pyplot as plt
import math
import pprint

from ismrmrdtools import show, transform
from sigpy.mri.app import TotalVariationRecon
from sigpy.mri import app, util
import sigpy as sp
import pandas

import boto3
from botocore import UNSIGNED
from botocore.client import Config

import os

# import ReadWrapper
import read_ocmr as read

def main1():
    # ---
    # Read k-space from h5 file and display scan parameters
    # ---
    # Modify 'filename' as needed. Once the data is read using readwrapper (read_ismrmrd.py), it yields two outputs.
    # The first one is k-space, whose dimension is fixed as:
    #   [ kx, ky, kz ,coil, phase, set, slice, repetation, average ].
    # Anothor one is 'param', which includes some basic parameters of the scan, such as
    #   field of view (FOV, mm), temporal resolution (TRes, ms), flip angle (fligAngle_deg, degress).
    # Note, the readout dimension includes a factor of two oversampling,
    #   leading to FOV(1) that is twice the value selected on the scanner.

    # Load the data, display size of kData and scan parmaters
    filename = './data/us_0165_pt_1_5T.h5'
    kData,param = read.read_ocmr(filename);

    print('Dimension of kData: ', kData.shape)
    print('Scan paramters:')
    pprint.pprint(param)

    # kx: 周波数（Readout / サンプリング方向）
    # ky: 位相1（Phase Encoding / 間引き対象）
    # kz: 位相2（3D撮像用の奥行きエンコード）
    # coil: アンテナ（受信コイルのチャネル数）
    # phase: 時間（心拍などの時相・フレーム）
    # set: 種類（コントラストや条件のグループ）
    # slice: 階層（断面の位置）
    # rep: 周回（撮像全体の繰り返し）
    # average: 加算（ノイズ除去のための平均化）

    # ---
    # Display the sampling pattern
    # ---
    # Modify 'slc_idx' as needed. The default value is the central slice.
    # As shown in the following figure, this dataset is prospective undersampled
    #   with pseudo-random sampling and assymetry echo on.

    # Show the sampling Pattern
    # kData_tmp-[kx,ky,kz,coil,phase,set,slice,rep], samp-[kx,ky,kz,phase,set,slice,rep]
    dim_kData = kData.shape; CH = dim_kData[3]; SLC = dim_kData[6];
    kData_tmp = np.mean(kData, axis = 8); # average the k-space if average > 1
    samp = (abs(np.mean(kData_tmp, axis = 3)) > 0).astype(np.int32) # kx ky kz phase set slice

    #slc_idx = math.floor(SLC/2);
    for slc_idx in range(SLC):
        if True:
            plt.clf()
            fig1 = plt.figure(1); fig1.suptitle("Sampling Pattern", fontsize=14);

            plt.subplot2grid((1, 8), (0, 0), colspan=6);
            tmp = plt.imshow(np.transpose(np.squeeze(samp[:,:,0,0,0,slc_idx])), aspect= 'auto');
            plt.xlabel('kx');plt.ylabel('ky'); tmp.set_clim(0.0,1.0) # ky by kx
            # どれかのコイルでサンプリングしている(kx, ky)を表示

            plt.subplot2grid((1, 9), (0, 7),colspan=2);
            tmp = plt.imshow(np.squeeze(samp[int(dim_kData[0]/2),:,0,:,0,slc_idx]),aspect= 'auto');
            plt.xlabel('frame');plt.yticks([]); tmp.set_clim(0.0, 1.0) # ky by frame
            # どれかのコイルでサンプリングしている(frame(phase), ky)を表示

            plt.savefig(f'out/sampling_{slc_idx}.png')
            #plt.show()

        # ---
        # Display the time averaged image
        # ---
        # Time averaged image of the central slice, where the coil images are combined using SOS(sum of square.)

        # Average the k-sapce along phase(time) dimension
        kData_sl = kData_tmp[:,:,:,:,:,:,slc_idx,0];
        # print(kData_sl.shape)  # [ kx, ky, kz, coil, phase, set ]

        samp_avg =  np.repeat(np.sum(samp[:,:,:,:,:,slc_idx,0],3), CH, axis=3) + np.finfo(float).eps
        # print(samp_avg.shape)  # [ kx, ky, kz, coil ]

        kData_sl_avg = np.divide(np.squeeze(np.sum(kData_sl,4)), np.squeeze(samp_avg));
        #print(kData_sl_avg.shape)  # [ kx, ky, coil ]

        # kData_slを時間方向に足して、サンプリング数で割ることで、時間平均したk-spaceを得ている

        if False:
            kData_sl_avg = np.squeeze(kData_sl[:,:,:,:,0])
            print(kData_sl_avg.shape)  # [ kx, ky, coil ]

        im_avg = transform.transform_kspace_to_image(kData_sl_avg, [0,1]); # IFFT (2D image)
        im = np.sqrt(np.sum(np.abs(im_avg) ** 2, 2)) # Sum of Square
        plt.clf()
        fig2 = plt.figure(1); plt.imshow(np.transpose(im), vmin=0, vmax=0.8*np.amax(im), cmap = 'gray'); plt.axis('off'); # Show the image

        plt.savefig(f'out/image_{slc_idx}.png')
        #plt.show()

def main2():
    # Load the data, display size of kData and scan parmaters
    filename = './ocmr_data/us_0165_pt_1_5T.h5'
    kData,param = read.read_ocmr(filename);

    print('Dimension of kData: ', kData.shape)
    print('Scan paramters:')
    pprint.pprint(param)

    # kx: 周波数（Readout / サンプリング方向）
    # ky: 位相1（Phase Encoding / 間引き対象）
    # kz: 位相2（3D撮像用の奥行きエンコード）
    # coil: アンテナ（受信コイルのチャネル数）
    # phase: 時間（心拍などの時相・フレーム）
    # set: 種類（コントラストや条件のグループ）
    # slice: 階層（断面の位置）
    # rep: 周回（撮像全体の繰り返し）
    # average: 加算（ノイズ除去のための平均化）

    # Show the sampling Pattern
    # kData_tmp-[kx,ky,kz,coil,phase,set,slice,rep], samp-[kx,ky,kz,phase,set,slice,rep]
    dim_kData = kData.shape; CH = dim_kData[3]; SLC = dim_kData[6];
    kData_tmp = np.mean(kData, axis = 8); # average the k-space if average > 1
    samp = (abs(np.mean(kData_tmp, axis = 3)) > 0).astype(np.int32) # kx ky kz phase set slice

    slc_idx = math.floor(SLC/2);

    # ---
    # Display the time averaged image
    # ---
    # Time averaged image of the central slice, where the coil images are combined using SOS(sum of square.)

    # Average the k-sapce along phase(time) dimension
    kData_sl = kData_tmp[:,:,:,:,:,:,slc_idx,0];
    # print(kData_sl.shape)  # [ kx, ky, kz, coil, phase, set ]

    kData_sl_one = np.squeeze(kData_sl[:,:,:,:,0])
    print('Shape of kData_sl_one: ', kData_sl_one.shape)  # [ ky, kx, coil ]
    
    # kData_sl_one is [ky, kx, coil], transpose to [coil, kx, ky] for sigpy
    kData_2d_orig = kData_sl_one  # [ky, kx, coil]
    
    # Transpose to sigpy format: [coil, kx, ky]
    kData_2d = np.transpose(kData_2d_orig, (2, 1, 0))
    print('Shape of kData_2d (sigpy format): ', kData_2d.shape)
    
    # ---
    # Estimate coil sensitivity maps using sigpy
    # ---
    print('Estimating coil sensitivity maps...')
    try:
        from sigpy.mri import util as mri_util
        sens = mri_util.find_coil_sensitivities(kData_2d, kernel_width=6, thresh=0.02)
        print('Sensitivity maps estimated successfully')
    except Exception as e:
        print(f'Sensitivity estimation error: {e}')
        print('Using fallback method...')
        # Better sensitivity map estimation using ESPIRiT-like approach
        print('Using improved sensitivity estimation...')
        
        # Extract calibration region from k-space center
        ky_center, kx_center = kData_2d_orig.shape[0]//2, kData_2d_orig.shape[1]//2
        calib_size = 32  # Larger calibration region
        
        # Extract calibration data
        calib_ky_start = max(0, ky_center - calib_size//2)
        calib_ky_end = min(kData_2d_orig.shape[0], ky_center + calib_size//2)
        calib_kx_start = max(0, kx_center - calib_size//2)
        calib_kx_end = min(kData_2d_orig.shape[1], kx_center + calib_size//2)
        
        calib = kData_2d_orig[calib_ky_start:calib_ky_end, calib_kx_start:calib_kx_end, :]
        
        # Transform to image domain
        calib_img = np.fft.ifft2(calib, axes=(0, 1))
        
        # Estimate sensitivities using SVD-based approach
        ncoils = calib_img.shape[2]
        sens_calib = np.zeros_like(calib_img)
        
        for c in range(ncoils):
            # For each coil, compute sensitivity relative to sum-of-squares
            coil_img = calib_img[:, :, c]
            sos_img = np.sqrt(np.sum(np.abs(calib_img)**2, axis=2))
            sens_calib[:, :, c] = coil_img / (sos_img + 1e-10)
        
        # Create full FOV sensitivity maps
        sens = np.zeros_like(kData_2d_orig, dtype=np.complex64)
        sens[calib_ky_start:calib_ky_end, calib_kx_start:calib_kx_end, :] = sens_calib
        
        # Transform back to k-space domain
        sens = np.fft.fft2(sens, axes=(0, 1))
    
    # Transpose sensitivity maps to sigpy format: [coil, kx, ky]
    sens = np.transpose(sens, (2, 1, 0))
    print('Sensitivity maps shape (sigpy format):', sens.shape)
    
    # Check sampling pattern and decide reconstruction approach
    samp_mask = (samp[:,:,0,0,0,slc_idx,0] > 0).astype(bool)
    sampling_ratio = np.sum(samp_mask) / samp_mask.size
    print(f'Sampling ratio: {sampling_ratio:.3f} ({np.sum(samp_mask)}/{samp_mask.size} points)')
    
    # If sampling ratio is high (>0.8), TV regularization might not be needed
    if sampling_ratio > 0.8:
        print('High sampling ratio detected - using simple IFFT reconstruction')
        # Simple IFFT reconstruction
        img_tv_sos = np.sqrt(np.sum(np.abs(np.fft.ifft2(kData_2d, axes=(1, 2)))**2, axis=0))
        print('Simple IFFT reconstruction completed')
    else:
        print('Low sampling ratio - proceeding with TV reconstruction')
    print('\nRunning Total Variation Reconstruction...')
    print(f'  Input k-space shape: {kData_2d.shape}')
    print(f'  Sensitivity maps shape: {sens.shape}')
    
    try:
        device = sp.cpu_device
        xp = device.xp
        
        # Normalize k-space data for better reconstruction
        ksp_max = np.max(np.abs(kData_2d))
        if ksp_max > 0:
            kData_2d = kData_2d / ksp_max
            print(f'K-space normalized by factor: {ksp_max}')
        
        ksp = xp.array(kData_2d, dtype=xp.complex64)
        maps = xp.array(sens, dtype=xp.complex64)
        
        # Try different lambda values for comparison
        lambdas = [0.0001, 0.001, 0.01]
        results = []
        
        for i, lambd_tv in enumerate(lambdas):
            print(f'\nTesting lambda = {lambd_tv}')
            
            recon = TotalVariationRecon(ksp, maps, lamda=lambd_tv, max_iter=100, device=device)
            img_tv = np.array(recon.run())
            
            if img_tv.ndim == 2:
                img_tv_sos = np.abs(img_tv).T
            elif img_tv.ndim == 3:
                img_tv_sos = np.sqrt(np.sum(np.abs(img_tv)**2, axis=0))
            
            results.append(img_tv_sos)
            print(f'  Result shape: {img_tv_sos.shape}')
        
        # Use the best result (lambda = 0.001)
        img_tv_sos = results[1]
        
        # ---
        # Visualization
        # ---
        print('\nSaving reconstruction results...')
        
        # TV reconstruction only
        plt.figure(figsize=(8, 8))
        plt.imshow(np.transpose(img_tv_sos), cmap='gray')
        plt.title('Total Variation Reconstruction of kData_sl_one')
        plt.axis('off')
        plt.tight_layout()
        plt.savefig('out/tv_reconstruction.png', dpi=150, bbox_inches='tight')
        print('Saved: tv_reconstruction.png')
        
        # Comparison with time-averaged
        samp_avg = np.repeat(np.sum(samp[:,:,:,:,:,slc_idx,0], 3), CH, axis=3) + np.finfo(float).eps
        kData_sl_avg = np.divide(np.squeeze(np.sum(kData_sl, 4)), np.squeeze(samp_avg))
        im_avg = transform.transform_kspace_to_image(kData_sl_avg, [0, 1])
        im_avg_sos = np.sqrt(np.sum(np.abs(im_avg)**2, 2))
        
        plt.figure(figsize=(14, 6))
        
        # Use same scaling for both images for fair comparison
        vmax_common = 0.8 * max(np.amax(im_avg_sos), np.amax(img_tv_sos))
        
        plt.subplot(1, 2, 1)
        plt.imshow(np.transpose(im_avg_sos), vmin=0, vmax=vmax_common, cmap='gray')
        plt.title('Time-Averaged')
        plt.axis('off')
        
        plt.subplot(1, 2, 2)
        plt.imshow(np.transpose(img_tv_sos), vmin=0, vmax=vmax_common, cmap='gray')
        plt.title('Total Variation')
        plt.axis('off')
        
        plt.suptitle('Comparison: Time-Averaged vs TV Reconstruction', fontsize=14)
        plt.tight_layout()
        plt.savefig('out/tv_comparison.png', dpi=150, bbox_inches='tight')
        print('Saved: tv_comparison.png')
        
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()

def main3():
    # ---
    # Load the ocmr_data_attributes file into a pandas DataFrame
    # ---

    # NOTE: Change this to the S3 location when finalized
    ocmr_data_attributes_location = './ocmr_data_attributes.csv'

    df = pandas.read_csv('data/ocmr_data_attributes.csv')
    # Cleanup empty rows and columns
    df.dropna(how='all', axis=0, inplace=True)
    df.dropna(how='all', axis=1, inplace=True)

    # Show the first 10 items in the list
    #print(df.head(10))

    # ---
    # Filter the files based on their attributes
    # ---

    # This is a sample query that filters on file names that contain "fs_", scn equals "15avan", and viw equals "lax" 
    # (i.e. fully sampled, LAX view, collected on 1.5T Avanto)
    #selected_df = df.query ('`file name`.str.contains("fs_") and scn=="15avan" and viw=="lax"', engine='python')
    selected_df = df.query ('smp=="pse" and dur=="shr" and fov=="noa" and slices==1', engine='python')
    print(selected_df)

    # ---
    # Download each file from S3
    # ---

    # The local path where the files will be downloaded to
    download_path = './data'

    # Replace this with the name of the OCMR S3 bucket 
    bucket_name = 'ocmr'

    if not os.path.exists(download_path):
        os.makedirs(download_path)
        
    count=1
    s3_client = boto3.client('s3', config=Config(signature_version=UNSIGNED))

    # Iterate through each row in the filtered DataFrame and download the file from S3. 
    # Note: Test after finalizing data in S3 bucket
    for index, row in selected_df.iterrows():
        print('Downloading {} to {} (File {} of {})'.format(row['file name'], download_path, count, len(selected_df)))
        s3_client.download_file(bucket_name, 'data/{}'.format(row['file name']), '{}/{}'.format(download_path,row['file name']))
        count+=1
        
def main4():
    # ---
    # Load the ocmr_data_attributes file into a pandas DataFrame
    # ---

    # NOTE: Change this to the S3 location when finalized
    ocmr_data_attributes_location = './ocmr_data_attributes.csv'

    df = pandas.read_csv('data/ocmr_data_attributes.csv')
    # Cleanup empty rows and columns
    df.dropna(how='all', axis=0, inplace=True)
    df.dropna(how='all', axis=1, inplace=True)

    # Show the first 10 items in the list
    #print(df.head(10))

    # ---
    # Filter the files based on their attributes
    # ---

    # This is a sample query that filters on file names that contain "fs_", scn equals "15avan", and viw equals "lax" 
    # (i.e. fully sampled, LAX view, collected on 1.5T Avanto)
    #selected_df = df.query ('`file name`.str.contains("fs_") and scn=="15avan" and viw=="lax"', engine='python')
    selected_df = df.query ('smp=="pse" and dur=="shr" and fov=="noa" and slices==1', engine='python')
    print(selected_df)

    # ---

    # Iterate through each row in the filtered DataFrame and download the file from S3. 
    # Note: Test after finalizing data in S3 bucket
    for index, row in selected_df.iterrows():
        filestem = row['file name'].split('.')[0]

        # Load the data, display size of kData and scan parmaters
        filename = './data/' + row['file name']
        print('Loading file: ', filename)

        kData,param = read.read_ocmr(filename);

        print('Dimension of kData: ', kData.shape)
        #print('Scan paramters:')
        #pprint.pprint(param)

        # kx: 周波数（Readout / サンプリング方向）
        # ky: 位相1（Phase Encoding / 間引き対象）
        # kz: 位相2（3D撮像用の奥行きエンコード）
        # coil: アンテナ（受信コイルのチャネル数）
        # phase: 時間（心拍などの時相・フレーム）
        # set: 種類（コントラストや条件のグループ）
        # slice: 階層（断面の位置）
        # rep: 周回（撮像全体の繰り返し）
        # average: 加算（ノイズ除去のための平均化）

        # ---
        # Display the sampling pattern
        # ---
        # Modify 'slc_idx' as needed. The default value is the central slice.
        # As shown in the following figure, this dataset is prospective undersampled
        #   with pseudo-random sampling and assymetry echo on.

        # Show the sampling Pattern
        # kData_tmp-[kx,ky,kz,coil,phase,set,slice,rep], samp-[kx,ky,kz,phase,set,slice,rep]
        dim_kData = kData.shape; CH = dim_kData[3]; SLC = dim_kData[6];
        kData_tmp = np.mean(kData, axis = 8); # average the k-space if average > 1
        samp = (abs(np.mean(kData_tmp, axis = 3)) > 0).astype(np.int32) # kx ky kz phase set slice

        slc_idx = math.floor(SLC/2);
        if True:
            plt.clf()
            fig1 = plt.figure(1); fig1.suptitle("Sampling Pattern", fontsize=14);

            plt.subplot2grid((1, 8), (0, 0), colspan=6);
            tmp = plt.imshow(np.transpose(np.squeeze(samp[:,:,0,0,0,slc_idx])), aspect= 'auto');
            plt.xlabel('kx');plt.ylabel('ky'); tmp.set_clim(0.0,1.0) # ky by kx
            # どれかのコイルでサンプリングしている(kx, ky)を表示

            plt.subplot2grid((1, 9), (0, 7),colspan=2);
            tmp = plt.imshow(np.squeeze(samp[int(dim_kData[0]/2),:,0,:,0,slc_idx]),aspect= 'auto');
            plt.xlabel('frame');plt.yticks([]); tmp.set_clim(0.0, 1.0) # ky by frame
            # どれかのコイルでサンプリングしている(frame(phase), ky)を表示

            plt.savefig(f'out/{filestem}_sampling_{slc_idx}.png')
            #plt.show()

if __name__ == "__main__":
    main4()
