from PIL import Image
from enum import Enum
from sys import argv
# import os
import math
import argparse

ALPHABET = "`^\",:;Il!i~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
ALPHABET_LENGTH = len(ALPHABET)
CHARACTER_WIDTH = 3 # amount of times to repeat a char per pixel

class InstensityKind(Enum):
    AVERAGE = 1     
    LIGHTNESS = 2   
    LUMINOSITY = 3  # 0.21 R + 0.72 G + 0.07 B

def average(pixel_tuple):
    # (R, G, B) / 3
    return (pixel_tuple[0] + pixel_tuple[1] + pixel_tuple[2]) // 3

def lightness(pixel_tuple):
    # (max(R, G, B) + min(R, G, B)) / 2
    r = pixel_tuple[0]
    g = pixel_tuple[1]
    b = pixel_tuple[2]

    return (max(r, g, b) + min(r, g, b)) // 2

def luminosity(pixel_tuple):
    # 0.21 R + 0.72 G + 0.07 B
    r_weight = 0.21
    g_weight = 0.72
    b_weight = 0.07

    return (pixel_tuple[0] * r_weight) + (pixel_tuple[1] * g_weight) + (pixel_tuple[2] * b_weight)

def create_intensity_matrix(pixel_matrix, intensity_kind = InstensityKind.AVERAGE):
    # TODO: Impl Intensity option
    
    matrix = []
    for pixel_tuple in pixel_matrix:
        intensity = 0

        match intensity_kind:
            case InstensityKind.AVERAGE:
                intensity = average(pixel_tuple)
            case InstensityKind.LIGHTNESS:
                intensity = lightness(pixel_tuple)
            case InstensityKind.LUMINOSITY:
                intensity = luminosity(pixel_tuple)

        if intensity > 255:
            intensity = 255
        elif intensity < 0:
            intensity = 0
        
        matrix.append(intensity)
    
    return matrix

def linear_conversion(old_value, old_min, old_max, new_min, new_max):
    # Source - https://stackoverflow.com/a/929107
    #   OldRange = (OldMax - OldMin)  
    #   NewRange = (NewMax - NewMin)  
    #   NewValue = (((OldValue - OldMin) * NewRange) / OldRange) + NewMin
    old_range = old_max - old_min
    new_range = new_max - new_min
    
    return math.floor( (((old_value - old_min) * new_range) / old_range) + 0 )

def aspect_ratio(width, height):
    gcd = math.gcd(width, height)
    
    return (width // gcd, height // gcd)

def convert_image_width(orig_width, term_width):
    return linear_conversion(orig_width, 0, orig_width, 0, term_width)

def convert_intensity_to_ascii(intensity):
    return linear_conversion(intensity, 0, 255, 0, ALPHABET_LENGTH - 1)

def create_ascii_matrix(intensity_matrix):
    matrix = []
    for pixel_intensity in intensity_matrix:
        char_index = convert_intensity_to_ascii(pixel_intensity)
        if char_index > ALPHABET_LENGTH:
            print(char_index)
            char_index = ALPHABET_LENGTH - 1
        elif char_index < 0:
            print(char_index)
            char_index = 0
        char = ALPHABET[char_index]
        matrix.append(char * CHARACTER_WIDTH) # Fudge width with character repetition

    return matrix

def display(ascii_matrix, width):
    for row in range(0, len(ascii_matrix), width):
        for char in ascii_matrix[row : row + width - 1]:
            print(char, end='')
        print()

def print_usage():
    print(f'Usage: \n\t{argv[0]} /path/to/jpg -i (\'average\' | \'average\' | \'average\')')

def main():
    parser = argparse.ArgumentParser(
                        prog='ascii_art',
                        description='converts jpg images to ascii text art',)
    parser.add_argument(
            'filename', 
            type=str, 
            help='/path/to/jpg', 
            default='./ascii-pineapple.jpg')
    parser.add_argument(
            '-i', '--intensity', 
            default='avg', 
            help='the intensity algorithm to use during conversion', 
            metavar='(avg | lig | lum)',
            dest='intensity')
    args = parser.parse_args()

    image_path = args.filename

    intensity_kind = InstensityKind.AVERAGE
    
    if args.intensity != None:
        match args.intensity:
            case 'avg':
                intensity_kind = InstensityKind.AVERAGE
            case 'lig':
                intensity_kind = InstensityKind.LIGHTNESS
            case 'lum':
                intensity_kind = InstensityKind.LUMINOSITY
    

    # (terminal_columns, terminal_lines) = os.get_terminal_size()
    scale_divisor = 1
    
    image = Image.open(image_path)

    if image.width > 3000:
        scale_divisor = 9
    elif image.width > 2000:
        scale_divisor = 7
    elif image.width > 1000:
        scale_divisor = 5
    elif image.width > 300:
        scale_divisor = 2

    image = image.resize(
        size=(image.width // scale_divisor, image.height // scale_divisor)
    )

    print('Image successfully loaded!')
    print(f'Image size: {image.width} x {image.height}')

    pixels = list(image.get_flattened_data())

    intensity_matrix = create_intensity_matrix(pixels, intensity_kind)

    ascii_matrix = create_ascii_matrix(intensity_matrix)

    display(ascii_matrix, image.width)

if __name__ == "__main__":
    main()