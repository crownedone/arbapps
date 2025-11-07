import argparse
from .snake import Snake

parser = argparse.ArgumentParser(description='Snake game')
parser.add_argument('--speed', type=float, default=0.15)
parser.add_argument('--food', type=int, default=3)
parser.add_argument('--players', type=int, default=1, choices=[1,2,3,4])

Snake(parser).start()

