#!/usr/bin/env python3
"""
Image Optimization Script for Vintage Sports Cards
Optimizes images for web display to improve loading speed
"""

from PIL import Image
import os
import sys
from pathlib import Path

def optimize_image(input_path, output_path, max_width=800, quality=85):
    """
    Optimize an image for web display
    
    Args:
        input_path: Path to original image
        output_path: Path for optimized image
        max_width: Maximum width in pixels (default 800)
        quality: JPEG quality 1-100 (default 85)
    """
    try:
        with Image.open(input_path) as img:
            # Convert to RGB if necessary (handles RGBA, grayscale, etc.)
            if img.mode in ('RGBA', 'LA', 'P'):
                # Create white background for transparency
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Calculate new dimensions maintaining aspect ratio
            original_width, original_height = img.size
            if original_width > max_width:
                ratio = max_width / original_width
                new_height = int(original_height * ratio)
                img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
            
            # Save with optimization
            img.save(output_path, 'JPEG', quality=quality, optimize=True, progressive=True)
            
            # Get file sizes
            original_size = os.path.getsize(input_path) / 1024  # KB
            new_size = os.path.getsize(output_path) / 1024  # KB
            savings = ((original_size - new_size) / original_size) * 100
            
            return {
                'original_size': original_size,
                'new_size': new_size,
                'savings_percent': savings,
                'dimensions': img.size
            }
    except Exception as e:
        print(f"Error optimizing {input_path}: {e}")
        return None

def main():
    uploads_dir = Path('static/uploads')
    
    if not uploads_dir.exists():
        print("❌ uploads directory not found!")
        return
    
    print("🚀 OPTIMIZING IMAGES FOR FAST LOADING...")
    print("=" * 50)
    
    total_original = 0
    total_optimized = 0
    processed = 0
    
    # Find all image files
    image_files = []
    for ext in ['*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG']:
        image_files.extend(uploads_dir.glob(ext))
    
    if not image_files:
        print("No image files found!")
        return
    
    print(f"Found {len(image_files)} images to optimize...")
    print()
    
    for image_path in image_files:
        # Skip if already optimized (has '_opt' in name)
        if '_opt' in image_path.stem:
            continue
            
        # Create optimized filename
        optimized_path = image_path.parent / f"{image_path.stem}_opt.jpg"
        
        print(f"📸 Processing: {image_path.name}")
        
        result = optimize_image(image_path, optimized_path)
        
        if result:
            total_original += result['original_size']
            total_optimized += result['new_size']
            processed += 1
            
            print(f"   ✅ {result['original_size']:.0f}KB → {result['new_size']:.0f}KB ({result['savings_percent']:.1f}% smaller)")
            print(f"   📐 Dimensions: {result['dimensions'][0]}x{result['dimensions'][1]}")
        else:
            print(f"   ❌ Failed to process")
        print()
    
    if processed > 0:
        total_savings = ((total_original - total_optimized) / total_original) * 100
        print(f"📊 OPTIMIZATION COMPLETE!")
        print(f"   Images processed: {processed}")
        print(f"   Total size reduction: {total_savings:.1f}%")
        print(f"   Before: {total_original/1024:.1f}MB")
        print(f"   After: {total_optimized/1024:.1f}MB")
        print(f"   Saved: {(total_original-total_optimized)/1024:.1f}MB")
        print()
        print("💡 TIP: Update your database to use the '_opt.jpg' versions for faster loading!")

if __name__ == "__main__":
    main()