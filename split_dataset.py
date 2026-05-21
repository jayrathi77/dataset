import os
import shutil
import random

# Source and target directories
source_dir = r"c:\Users\Asus\Downloads\archive (4)\Fruit And Vegetable Diseases Dataset"
target_dir = r"c:\Users\Asus\Downloads\archive (4)\dataset"

# Splits configuration
splits = ["train", "validation", "test"]
classes = ["fresh", "spoiled"]
target_total = 5000

def create_directories():
    """Create target directories if they do not exist."""
    for split in splits:
        for cls in classes:
            path = os.path.join(target_dir, split, cls)
            os.makedirs(path, exist_ok=True)
            print(f"Ensured folder exists: {path}")

def get_class_from_category(category):
    """Map source category name to 'fresh' or 'spoiled'."""
    category_lower = category.lower()
    if "healthy" in category_lower:
        return "fresh"
    elif "rotten" in category_lower or "spoiled" in category_lower:
        return "spoiled"
    else:
        # Fallback for unmapped pattern (though shouldn't happen for folders)
        raise ValueError(f"Unknown class mapping for category: {category}")

def split_and_move():
    """Perform random split and move files to target directories up to target_total."""
    # Seed random generator for reproducibility
    random.seed(42)

    categories = [d for d in os.listdir(source_dir) if os.path.isdir(os.path.join(source_dir, d))]
    
    # 1. First pass: count total original files across all categories
    category_files = {}
    original_total = 0
    for category in categories:
        cat_path = os.path.join(source_dir, category)
        files = [f for f in os.listdir(cat_path) if os.path.isfile(os.path.join(cat_path, f))]
        category_files[category] = files
        original_total += len(files)

    print(f"Total original files: {original_total}")
    print(f"Target total files: {target_total}")

    # 2. Second pass: Calculate target selection count for each category
    category_targets = {}
    running_sum = 0
    for i, category in enumerate(categories):
        num_files = len(category_files[category])
        if i == len(categories) - 1:
            # Ensure the last category adjusts for any rounding discrepancies
            category_targets[category] = target_total - running_sum
        else:
            target = round(num_files * (target_total / original_total))
            category_targets[category] = target
            running_sum += target

    total_moved = 0
    
    # 3. Third pass: Shuffle, slice, partition, and move
    for category in categories:
        cls = get_class_from_category(category)
        cat_path = os.path.join(source_dir, category)
        files = category_files[category]
        target_count = category_targets[category]
        
        # Randomly shuffle files
        random.shuffle(files)
        
        # Take only the target count of files for this category
        selected_files = files[:target_count]
        
        # Calculate split points for the selected files
        train_end = int(target_count * 0.70)
        val_end = train_end + int(target_count * 0.15)
        
        split_files = {
            "train": selected_files[:train_end],
            "validation": selected_files[train_end:val_end],
            "test": selected_files[val_end:]
        }
        
        print(f"\nCategory: {category} (Original: {len(files)}, Selected: {target_count}, Class: {cls})")
        for split, split_list in split_files.items():
            print(f"  - {split}: {len(split_list)} files")
            
            dest_dir = os.path.join(target_dir, split, cls)
            for f in split_list:
                src_file_path = os.path.join(cat_path, f)
                dest_file_path = os.path.join(dest_dir, f)
                
                # Check for collision
                if os.path.exists(dest_file_path):
                    print(f"Warning: Destination file already exists: {dest_file_path}. Skipping.")
                    continue
                
                # Move file
                shutil.move(src_file_path, dest_file_path)
                total_moved += 1

    print(f"\nSuccessfully moved {total_moved} files.")

def clean_up():
    """Delete empty category directories."""
    categories = [d for d in os.listdir(source_dir) if os.path.isdir(os.path.join(source_dir, d))]
    for category in categories:
        cat_path = os.path.join(source_dir, category)
        if len(os.listdir(cat_path)) == 0:
            os.rmdir(cat_path)
            print(f"Removed empty source directory: {cat_path}")

def print_final_counts():
    """Count files in each folder and print final summary."""
    print("\n--- Final Image Count ---")
    grand_total = 0
    for split in splits:
        for cls in classes:
            path = os.path.join(target_dir, split, cls)
            if os.path.exists(path):
                count = len(os.listdir(path))
                grand_total += count
                print(f"dataset/{split}/{cls}: {count} images")
    print(f"Grand Total in dataset/: {grand_total} images")

if __name__ == "__main__":
    create_directories()
    split_and_move()
    clean_up()
    print_final_counts()
