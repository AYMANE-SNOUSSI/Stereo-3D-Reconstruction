import cv2
import numpy as np
import open3d as o3d
import re
import os

def parse_middlebury_calib(calib_path):
    """Extrait les paramètres de calibration du fichier calib.txt de Middlebury."""
    print("Lecture du fichier de calibration...")
    params = {}
    with open(calib_path, 'r') as f:
        for line in f:
            key, value = line.strip().split('=')
            params[key] = value
            
    # Extraction des valeurs de la matrice cam0
    # Format: cam0=[f 0 cx; 0 f cy; 0 0 1]
    cam0_str = params['cam0'].replace('[', '').replace(']', '').replace(';', '')
    cam0_values = [float(x) for x in cam0_str.split()]
    focal_length = cam0_values[0]
    cx0 = cam0_values[2]
    cy = cam0_values[5]
    
    # Extraction cx1 depuis cam1
    cam1_str = params['cam1'].replace('[', '').replace(']', '').replace(';', '')
    cam1_values = [float(x) for x in cam1_str.split()]
    cx1 = cam1_values[2]
    
    baseline = float(params['baseline'])
    
    # Construction de la Matrice de Reprojection Q
    Q = np.float32([
        [1, 0, 0, -cx0],
        [0, 1, 0, -cy],
        [0, 0, 0, focal_length],
        [0, 0, -1.0/baseline, (cx0 - cx1)/baseline]
    ])
    
    return Q

def main():
    # Chemins des fichiers
    imgL_path = 'data/im0.png'
    imgR_path = 'data/im1.png'
    calib_path = 'data/calib.txt'

    if not os.path.exists(imgL_path):
        print("Erreur: Placez im0.png, im1.png et calib.txt dans un dossier 'data'.")
        return

    # 1. Charger les images
    print("Chargement des images stéréoscopiques...")
    imgL = cv2.imread(imgL_path)
    imgR = cv2.imread(imgR_path)
    
    grayL = cv2.cvtColor(imgL, cv2.COLOR_BGR2GRAY)
    grayR = cv2.cvtColor(imgR, cv2.COLOR_BGR2GRAY)

    # 2. Obtenir la matrice Q
    Q = parse_middlebury_calib(calib_path)

    # 3. Calcul de la Carte de Disparité avec StereoSGBM optimisé
    print("Calcul de la profondeur (SGBM)...")
    window_size = 5
    min_disp = 0
    num_disp = 16 * 16 # La moto a besoin d'une grande plage de disparité
    
    stereo = cv2.StereoSGBM_create(
        minDisparity=min_disp,
        numDisparities=num_disp,
        blockSize=window_size,
        P1=8 * 3 * window_size**2,
        P2=32 * 3 * window_size**2,
        disp12MaxDiff=1,
        uniquenessRatio=10,
        speckleWindowSize=100,
        speckleRange=32,
        preFilterCap=63,
        mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY
    )

    disparity = stereo.compute(grayL, grayR).astype(np.float32) / 16.0

    # Affichage de la carte de disparité (pour la vidéo)
    # On normalise pour l'affichage visuel
    disp_vis = cv2.normalize(disparity, None, alpha=0, beta=255, norm_type=cv2.NORM_MINMAX, dtype=cv2.CV_8U)
    disp_color = cv2.applyColorMap(disp_vis, cv2.COLORMAP_JET)
    cv2.imshow("1. Carte de Disparite (Profondeur)", disp_color)
    cv2.waitKey(2000) # Laisse l'image 2 secondes

    # 4. Reprojection 3D
    print("Génération du Nuage de Points 3D...")
    points_3D = cv2.reprojectImageTo3D(disparity, Q)

    # 5. Nettoyage pour Open3D
    # On enlève le bruit de fond (disparité trop faible) et on associe les couleurs
    mask_map = disparity > min_disp
    output_points = points_3D[mask_map]
    
    colors = cv2.cvtColor(imgL, cv2.COLOR_BGR2RGB)
    output_colors = colors[mask_map] / 255.0

    # 6. Affichage avec Open3D
    print("Lancement de l'interface 3D. Utilisez la souris pour interagir.")
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(output_points)
    pcd.colors = o3d.utility.Vector3dVector(output_colors)
    
    # Correction de l'orientation pour que l'image ne soit pas à l'envers
    pcd.transform([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1]])

    o3d.visualization.draw_geometries([pcd], window_name="2. Resultat: Reconstruction 3D")

if __name__ == "__main__":
    main()