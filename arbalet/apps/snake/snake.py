#!/usr/bin/env python
"""
    Copyright 2016:
        Tomas Beati
        Maxime Carere
        Nicolas Verdier
    License: GPL version 3 http://www.gnu.org/licenses/gpl.html

    Arbalet - ARduino-BAsed LEd Table
    Copyright 2015 Yoan Mollard - Arbalet project - http://github.com/arbalet-project
    License: GPL version 3 http://www.gnu.org/licenses/gpl.html
"""
import random

from attr import dataclass
from arbalet.core import Application, Rate

LEFT=(0,-1)
RIGHT=(0, 1)
DOWN=(1, 0)
UP=(-1, 0)

@dataclass
class Player:
    id: int
    color: str
    head: tuple
    queue: list
    direction: tuple

def quadrant_pos(i, spacing=0.5):
    # Quadrants: 0=Q1, 1=Q2, 2=Q3, 3=Q4
    q = i % 4
    dx = [-1, 1, -1, 1][q] * spacing
    dy = [1, 1, -1, -1][q] * spacing
    return (dx, dy)

class Snake(Application):
    BG_COLOR = 'black'
    PLAYER_COLOR=['darkred', 'darkblue', 'darkyellow', 'darkviolet']
    FOOD_COLOR='green'
    
    def __init__(self, argparser, touch_mode='quadridirectional'):
        Application.__init__(self, argparser, touch_mode=touch_mode)
        #self.DIRECTION=DOWN
        #self.HEAD=(5,5)
        #self.queue=[self.HEAD]
        self.FOOD_POSITIONS={}
        self.rate=2
        self.rate_increase=self.args.speed
        self.start_food=self.args.food
        self.players = []
        for i in range(self.args.players):
            q = i % 4
            posx = [-1, 1, -1, 1][q] * (self.width//4)
            posy = [1, 1, -1, -1][q] * (self.height//4)
            startpos = (posx, posy)
            self.players.append(
                Player(id=i,
                       color=self.PLAYER_COLOR[q], 
                       head=startpos,
                       queue=[startpos],
                       direction=[DOWN, UP, RIGHT, LEFT][q]
                )
            )

    def handle_input(self):
        self.process_events()
        for i, player in enumerate(self.players):
            cmd = self.multiplayer[i]
            print(f"Player {i} command: {cmd}")
            if cmd['special']:
                continue
            if cmd['right']:
                player.direction = RIGHT
            elif cmd['left']:
                player.direction = LEFT
            elif cmd['up']:
                player.direction = UP
            elif cmd['down']:
                player.direction = DOWN

    def process_extras(self, x=None, y=None):
        pass

    def p_in_player(self, pos):
        for p in self.players:
            if pos in p.queue:
                return True
        return False
    
    def spawn_food(self, quantity=4):
        for _ in range(0,quantity):
            while True:
                f=(random.randint(0,self.height-1),random.randint(0,self.width-1))
                if f not in self.FOOD_POSITIONS and not self.p_in_player(f):
                    break
                        
            self.FOOD_POSITIONS[f]=True
            self.model.set_pixel(f[0], f[1], self.FOOD_COLOR)

    def run(self):
        rate = Rate(self.rate)

        self.model.set_all(self.BG_COLOR)
        for p in self.players:
            self.model.set_pixel(p.head[0], p.head[1], p.color)
            
        self.spawn_food(self.start_food)
        for x,y in self.FOOD_POSITIONS:
            self.model.set_pixel(x, y, self.FOOD_COLOR)
        
        while True:
            rate.sleep_dur=1/self.rate
            with self.model:
                self.handle_input()
                
                continue_game=True
                # update player positions:
                for p in self.players:
                    new_pos=((p.head[0]+p.direction[0])%self.height, (p.head[1]+p.direction[1])%self.width)
                    #check
                    if new_pos in p.queue:
                        continue_game=False
                        break
                    if self.p_in_player(new_pos):
                        continue_game=False
                        break
                    p.head=new_pos  
                    self.model.set_pixel(new_pos[0],new_pos[1],p.color)
                    p.queue.append(new_pos)
                    

                    if new_pos not in self.FOOD_POSITIONS:
                        x, y=p.queue.pop(0)
                        self.model.set_pixel(x, y, self.BG_COLOR)
                        self.process_extras(x, y)
                    else:
                        del self.FOOD_POSITIONS[new_pos]
                        self.spawn_food(1)
                        self.rate+=self.rate_increase
                        self.process_extras()
                if not continue_game:
                    break
            rate.sleep()
        self.game_over()
        exit()

    def game_over(self):
        print("Game OVER")
        self.model.flash()
        self.model.write("GAME OVER! Scores: {}".format(", ".join(str(len(p.queue)) for p in self.players)), 'deeppink')

