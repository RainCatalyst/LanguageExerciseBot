from korean_romanizer.romanizer import Romanizer
from thefuzz import fuzz

alphabet = 'abcdefghijklmnopqrstuvwxyz'

def compare_words(source, target):
    for letter in source.lower():
        if letter in alphabet:
            return 0
    source_r = Romanizer(source).romanize()
    target_r = Romanizer(target).romanize()
    return fuzz.partial_ratio(source_r, target_r)
