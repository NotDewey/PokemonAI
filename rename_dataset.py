import os

# Ruta base que se ve en tu captura
base_path = "/Volumes/DevSSD/Datasets/pokemon_dataset"

def rename_pokemon_images():
    # Recorremos cada carpeta (Beheeyem, Bronzong, etc.)
    for folder_name in os.listdir(base_path):
        folder_path = os.path.join(base_path, folder_name)
        
        # Solo entramos si es una carpeta
        if os.path.isdir(folder_path):
            print(f"Procesando: {folder_name}")
            
            # Listamos las imágenes dentro y las ordenamos
            images = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            images.sort()
            
            # Renombramos una por una
            for i, filename in enumerate(images, start=1):
                old_file = os.path.join(folder_path, filename)
                # Creamos el nuevo nombre: img1.jpg, img2.jpg...
                extension = os.path.splitext(filename)[1]
                new_name = f"img{i}{extension}"
                new_file = os.path.join(folder_path, new_name)
                
                os.rename(old_file, new_file)

if __name__ == "__main__":
    rename_pokemon_images()
    print("¡Renombrado masivo completado! ✅")
