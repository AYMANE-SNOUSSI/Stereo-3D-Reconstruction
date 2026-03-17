# 👁️ Projet de Vision par Ordinateur : Reconstruction 3D Stéréoscopique

**Auteur :** Aymane Snoussi  
**Module :** Computer Vision  

## 📝 Description du Projet
Ce projet met en pratique les concepts de vision stéréoscopique vus en cours (*Part 4 : Camera calibration and stereo*). L'objectif est de reconstruire une scène en 3 dimensions à partir d'une paire d'images (caméra gauche et caméra droite) en calculant la profondeur de chaque pixel.

Pour la présentation de ce projet, la **scène de la moto** (issue du dataset Middlebury) a été choisie comme exemple principal pour ses textures complexes et ses variations de profondeur intéressantes. 

> ⚠️ **Note :** Bien que ce projet soit présenté avec la scène de la moto, le code est générique et peut être appliqué à **n'importe quel autre exemple** ou paire stéréoscopique, à condition de fournir les images gauche/droite et les paramètres de calibration correspondants.

---

## ⚙️ Explication du Code (Pipeline de Traitement)

Le code s'inspire directement des concepts abordés dans les scripts de travaux pratiques (`OpCV10_calibrate.py` et `OpCV11_depthestimation.py`) et suit une logique en trois étapes :

### 1. Paramètres de Caméra et Matrice Q
D'après la théorie géométrique de la vision stéréo, nous avons besoin des paramètres intrinsèques (focale) et extrinsèques (baseline). Le code lit ces données depuis un fichier de calibration pour construire la **matrice de reprojection Q**. Cette matrice est indispensable pour convertir les coordonnées 2D (u, v) et la disparité en coordonnées 3D réelles (X, Y, Z).

### 2. Calcul de la Disparité (Stereo Matching)
Comme expliqué dans les équations épipolaires du cours, un point 3D projeté sur la caméra gauche se trouvera sur la même ligne horizontale sur la caméra droite (après rectification).
* Le script utilise l'algorithme `cv2.StereoSGBM_create` (Semi-Global Block Matching).
* L'algorithme calcule la **disparité**, c'est-à-dire le décalage en pixels entre l'image gauche et droite. Un grand décalage signifie que l'objet est proche de la caméra.

### 3. Reprojection 3D et Filtrage
* La fonction `cv2.reprojectImageTo3D(disparity, Q)` est appliquée pour obtenir les points 3D bruts.
* Le code filtre ensuite les points invalides (disparité <= 0 ou points infinis) pour nettoyer le bruit de fond.
* Enfin, la bibliothèque `Open3D` est utilisée pour générer le nuage de points et lui appliquer les couleurs réelles de l'image source.

---

## 📊 Explication des Résultats

L'exécution du code génère deux résultats visuels majeurs qui prouvent le bon fonctionnement de l'algorithme :

### 1. La Carte de Disparité (Disparity Map)
C'est une image en 2D représentant la profondeur de la scène. Les valeurs d'intensité de gris (ou les couleurs) correspondent à la distance : les objets les plus proches de la caméra (comme la roue avant de la moto) se détachent clairement de l'arrière-plan.

> ![Carte de Disparité](Resultats/disparite.png) 
> *(Carte de profondeur calculée par l'algorithme SGBM)*

### 2. Le Nuage de Points 3D (Point Cloud)
C'est le résultat final et interactif. La moto est reconstruite dans un espace en 3 dimensions. On peut observer les vides (occlusions) derrière les objets, ce qui est caractéristique d'une reconstruction stéréoscopique calculée mathématiquement depuis un seul point de vue binoculaire.

> ![Nuage de Points 3D Moto](Resultats/demo_3d.gif)
> *(Capture de l'animation Open3D montrant la scène reconstruite)*

---

## 📂 Structure du Projet

```text
📁 Projet_Reconstruction_3D_SNOUSSI/
│
├── 📁 Code/
│   └── main_reconstruction.py    # Code source Python (SGBM + Open3D)
│
├── 📁 Data/
│   ├── im0.png                   # Image gauche
│   ├── im1.png                   # Image droite 
│   └── calib.txt                 # Fichier de calibration
│
├── 📁 Resultats/
│   ├── video_demonstration.mp4   # Enregistrement vidéo des résultats
│   ├── demo_3d.gif               # Animation du rendu Open3D
│   └── disparite.png             # Image de la carte de profondeur
│
├── README.md                     # Ce document
└── requirements.txt              # Dépendances du projet