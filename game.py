from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random
import json
import os

app = Ursina()

textures = {
    1: load_texture("assets/textures/grass.png"),
    2: load_texture("assets/textures/dirt.png"),
    3: load_texture("assets/textures/wood.png"),
    4: load_texture("assets/textures/brick.png"),
    5: load_texture("assets/textures/stone.png")
}

sky_bg = load_texture("assets/textures/sky.png")
build_sound = Audio("assets/sounds/build_sound.wav", loop=False, autoplay=False)

block_pick = 1
blocks = []
trees = []
SAVE_PATH = "save_world.json"

class Block(Button):
    def __init__(self, position=(0,0,0), texture=1, breakable=True):
        if isinstance(texture, int):
            tex = textures.get(texture, textures[1])
            texture_index = texture
        else:
            tex = texture            
            texture_index = next((k for k,v in textures.items() if v==texture), None)
        self.texture_index = texture_index
        super().__init__(
            parent=scene,
            position=position,
            texture=tex,
            model="cube",
            origin_y=0.5,
            scale=1,
            collider='box',
            color=Color(
                random.uniform(0.9, 1),
                random.uniform(0.9, 1),
                random.uniform(0.9, 1),
                1
            ),
            highlight_color=color.light_gray
        )
        self.breakable = breakable
        blocks.append(self)

    def input(self, key):
        if self.hovered:
            if key == "left mouse down":
                build_sound.play()
                Block(position=self.position + mouse.normal, texture=block_pick)
            elif key == "right mouse down" and self.breakable:
                build_sound.play()
                if self in blocks:
                    blocks.remove(self)
                destroy(self)

class Sky(Entity):
    def __init__(self):
        super().__init__(
            parent=scene,
            model="sphere",
            texture=sky_bg,
            scale=150,
            double_sided=True
        )

class Tree(Entity):
    def __init__(self, position=(0,0,0)):
        super().__init__(
            parent=scene,
            model="quad",
            texture=load_texture("assets/models/tree.png"),
            position=position,
            scale=(1,1,1),
            collider="box",
            double_sided=True
        )
        trees.append(self)

def generate_trees(num_trees=3, terrain_size=20):
    for _ in range(num_trees):
        x = random.randint(0, terrain_size - 1)
        y = 0
        z = random.randint(0, terrain_size - 1)
        Tree(position=(x,y,z))

def save_world(path=SAVE_PATH):
    data = {
        "blocks": [
            {"pos": [int(b.position.x), int(b.position.y), int(b.position.z)],
             "texture": b.texture_index if b.texture_index is not None else 1,
             "breakable": bool(b.breakable)}
            for b in blocks
        ],
        "trees": [
            {"pos": [int(t.position.x), int(t.position.y), int(t.position.z)]}
            for t in trees
        ],
        "player": [player.position.x, player.position.y, player.position.z] if 'player' in globals() else [10,10,10]
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def load_world(path=SAVE_PATH):
    if not os.path.exists(path):
        return False
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    for b in blocks[:]:
        if b in blocks:
            blocks.remove(b)
        destroy(b)
    for t in trees[:]:
        if t in trees:
            trees.remove(t)
        destroy(t)
    for bd in data.get("blocks", []):
        pos = tuple(bd["pos"])
        tex = bd.get("texture", 1)
        br = bd.get("breakable", True)
        Block(position=pos, texture=tex, breakable=br)
    for tr in data.get("trees", []):
        pos = tuple(tr["pos"])
        Tree(position=pos)
    if 'player' in globals():
        ppos = data.get("player", [10,10,10])
        player.position = tuple(ppos)
    return True

def generate_terrain():
    height = 5
    size = 20
    for z in range(size):
        for x in range(size):
            for y in range(height):
                if y == height - 1:
                    Block(position=(x,y,z), texture=1)
                elif y > height - 3:
                    Block(position=(x,y,z), texture=2)
                else:
                    Block(position=(x,y,z), texture=5)
            Block(position=(x,-1,z), texture=5, breakable=False)

def update():
    global block_pick
    for i in range(1, 6):
        if held_keys[str(i)]:
            block_pick = i
            break
    if held_keys["escape"]:
        application.quit()
    if player.y <= -5:
        player.position = (10, 10, 10)

def input(key):
    if key == 'k':
        save_world()
    if key == 'l':
        load_world()

player = FirstPersonController(position=(10, 10, 10))
player.cursor.visible = False
sky = Sky()
generate_terrain()
generate_trees()

if __name__ == "__main__":
    load_world()
    app.run()