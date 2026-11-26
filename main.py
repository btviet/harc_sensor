

import time
import matplotlib.pyplot as plt 
import numpy as np
import os
import vmbpy
import cv2
import tifffile 
from parameters import IMAGE_DIR

def test_camera_connection():
    with vmbpy.VmbSystem.get_instance() as vmb:
        
        cameras = vmb.get_all_cameras()
        print(f"Found {len(cameras)} camera(s).")

        if not cameras:
            print("No camera connected")
            return

        # Access the first available camera
        target_camera = cameras[0]
        
        # Cameras must be opened using a nested 'with' context manager
        with target_camera as cam:
            print(f"Successfully opened: {cam.get_id()}")
            
            try:
                model_feature = cam.get_feature_by_name("DeviceModelName")
                print(f"Model Name: {model_feature.get()}")
            except vmbpy.VmbFeatureError:
                print("Could not read DeviceModelName feature.")


def take_picture():
    cam_temp = []
    timestamp = []
    frame_durations = []
    with vmbpy.VmbSystem.get_instance() as vmb:
        cameras = vmb.get_all_cameras()
        
        if not cameras:
            print("No cameras found!")
            return
            
        cam = cameras[0]
       
       
        with cam:
            print(f"Connected to: {cam.get_id()}")
            
            temp_feature = cam.get_feature_by_name("DeviceTemperature")
              
            """ cam.ExposureAuto.set('Off')
            cam.Exposure.set(9999859.758)"""
            exposure_feature = cam.get_feature_by_name('ExposureTime')
            exposure_feature.set(1000000.0)
            while True:
             current_temp = temp_feature.get()
             print(f"\rCurrent Temperature: {current_temp:.3f}°C", end="", flush=True)
            
             if current_temp >= 40.9:
                print(f"\nTarget reached ({current_temp:.3f}°C)! Starting capture sequence immediately...")
                break
                
             time.sleep(0.5) 
            print("Taking a picture...")
            
            start_time = time.time()
            
            temp1 = temp_feature.get()
            cam_temp.append(temp1)
            timestamp.append(0.0)

            script_start_time = time.time()
            img_count = 0
        
            print("Stream active. Capturing back-to-back frames...")
        
        
            frame_start = time.perf_counter()

            for frame in cam.get_frame_generator(limit=4, timeout_ms=3600000):
             frame_end = time.perf_counter()
             duration = frame_end - frame_start
             frame_durations.append(duration)
            
             img_count += 1
             
            
             if frame.get_status() == vmbpy.FrameStatus.Complete:
                print("Frame captured successfully!")
                image_data = frame.as_numpy_ndarray()
                scaled_data = (image_data << 4).astype(np.uint16) 
                filename = f"image_{img_count+1}.tiff"
                tifffile.imwrite(filename, scaled_data, compression=None)
                #cv2.imwrite(filename, frame.as_opencv_image())
                #cv2.imwrite(filename, image_data.as_opencv_image())
                print(cam.get_pixel_format())
                print(cam.get_feature_by_name('ExposureTime'))
                temp_f = cam.get_feature_by_name("DeviceTemperature")
                temp2 = temp_f.get()
                cam_temp.append(temp2)
                timestamp.append((time.time() - start_time))

           
    print(cam_temp)
    print(timestamp)
    plt.figure(figsize=(10, 10))
    plt.plot(timestamp, cam_temp, marker='o', color='red', linestyle='-', linewidth=1.5)
    plt.title('Camera Temperature Over Time ')
    plt.xlabel('Time (seconds)')
    plt.ylabel('Temperature (°C)')
    
    plt.grid(True)

    if not os.path.exists(IMAGE_DIR):
        os.makedirs(IMAGE_DIR )
    plt.savefig(IMAGE_DIR / 'temperature_plot.png', dpi=300, bbox_inches='tight')
    print("Graph saved")

    plt.show()


if __name__ == "__main__":
    test_camera_connection()
    print("hello world")
