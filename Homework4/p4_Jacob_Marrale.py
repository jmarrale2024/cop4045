# Homework 4

import numpy as np

import image_blur


# Question 4a:
def img_miniature(img: np.ndarray, kernel_sizes: tuple = (21, 15, 11, 7, 3, 1, 1, 3, 7, 11, 15, 21)) -> np.ndarray:
    """ Returns a copy of img with miniature effect applied 
    
        The image is split into len(kernel_sizes) horizontal slices of equal height
        Slice i which is counted from the top is blurred with a kernel_sizes[i] x kernel_sizes[i] 
        grid of equal weights
    
    """

    if len(set(kernel_sizes)) < 3:
        raise ValueError("need at least 3 different blurring levels")
    for size in kernel_sizes:
        if size < 1 or size % 2 == 0:
            raise ValueError(f"kernel sizes must be positive and odd ints")

    (h, w, _) = img.shape
    slices = len(kernel_sizes)
    pad = max(kernel_sizes) // 2

    # Repeat border pixels outward by pad pixels on every side, so each
    # slice can be blurred together. without this img_blur leaves dark line along the edges of every slice
    
    padded = np.pad(img, ((pad, pad), (pad, pad), (0, 0)), mode="edge")

    result = img.copy()
    for i in range(slices):
        size = kernel_sizes[i]
        if size == 1:
            continue     # this slice stays unblurred
        top = i * h // slices
        bottom = (i + 1) * h // slices
        # the slice plus pad extra rows above and below
        band = padded[top:bottom + 2 * pad]
        blurred = image_blur.img_blur(band, np.ones((size, size)))
        # keep only the slice itself, dropping the extra rows and columns
        result[top:bottom] = blurred[pad:pad + bottom - top, pad:pad + w]
    return result


# Question 4b:
def main():
    """ Loads a photo, applies the miniature effect and saves the result """
    filename = "Grand_Teton-800-480.jpg"
    img = image_blur.image_load(filename)
    miniature = img_miniature(img)
    saved_filename = image_blur.fmt_save_filename(filename, "miniature")
    image_blur.image_save(saved_filename, miniature)
    print(f"File {filename} with miniature effect saved to {saved_filename}")
    print("Jacob Marrale , 23779685")


if __name__ == "__main__":
    main()