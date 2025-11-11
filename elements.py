import numpy as np
import pygame
import soundfile as sf
import sounddevice as sd
import mido

WIDTH = 200
HEIGHT = 150
CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2
fps = 60.0
dt = 1/fps
BPM = 83
time_elapsed = 0
red_change_time = 119
audio_file = "assets/dont-go-remake8.mp3"

file = mido.MidiFile("assets/dont-go-remake.mid")

def calculate_bg_color(time):
    if time > red_change_time:
        new_length = file.length-red_change_time
        new_time = time-red_change_time
        r = (new_time/new_length)*27
        g = (new_time/new_length)*23
        b = (new_time/new_length)*54
        return pygame.Color(int(r), int(g), int(b))
    return pygame.Color(0, 0, 0)

pygame.init()
running = True

pygame.font.init()
font = pygame.font.SysFont("Inconsolata", 10)
text = font.render("lol", False, (255, 255, 255))

class Goniometer(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.audio_data, self.sample_rate = sf.read(audio_file)
        self.audio_data = self.audio_data / np.max(np.abs(self.audio_data))
        self.left = self.right = self.points = []
        self.buffer = 1024
        self.image = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.image.set_alpha(255)
        self.rect = self.image.get_rect()
        self.max_scale = HEIGHT
        self.scale = 1.0
        self.current_scale = self.max_scale*self.scale
        self.color = pygame.Color(255, 255, 255)

    def set_scale(self, scale):
        self.scale = scale
        self.current_scale = self.max_scale*self.scale

    def update(self):
        if (len(self.points) > 2):
            self.image = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(self.image, self.color, self.points, 2)
        self.next_frame()

    def next_frame(self):
        global time_elapsed
        pos_hz = int(time_elapsed * self.sample_rate)
        self.chunk = self.audio_data[pos_hz:pos_hz + self.buffer]
        self.left = self.chunk[:, 0]
        self.right = self.chunk[:, 1]
        self.points.clear()
        for L, R in zip(self.left, self.right):
            self.points.append(pygame.math.Vector2(L * self.current_scale + CENTER_X, R * self.current_scale + CENTER_Y))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

    def set_color(self, color):
        self.color = color

    def fade_color(self, time):
        new_length = 177-red_change_time
        new_time = time-red_change_time
        proportion = new_time/new_length
        if proportion < 0 or proportion > 1:
            return
        r = 255-(255-255)*proportion
        g = 255-(255-0)*proportion
        b = 255-(255-0)*proportion
        #print(r, g, b, proportion)
        self.set_color(pygame.Color(int(r), int(g), int(b)))

class Still(pygame.sprite.Sprite):
    def __init__(self, filename, color=None):
        super().__init__()
        self.image = pygame.image.load(filename)
        self.rect = self.image.get_rect()
        self.opacity = 255
        if color:
            self.image.fill(color=color, special_flags=pygame.BLEND_RGB_ADD)

    def update_opacity(self, new_opacity):
        self.opacity = new_opacity
        self.image.set_alpha(int(self.opacity))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

class Pulse(pygame.sprite.Sprite):
    def __init__(self, color1, color2):
        super().__init__()
        self.spritesheet = pygame.image.load("assets/pulse-animated-dithering.png")
        self.color1 = color1
        self.color2 = color2
        self.spritesheet.fill(color=self.color1, special_flags=pygame.BLEND_RGB_ADD)
        self.animation = []
        self.total_frames = 10
        for x in range(self.total_frames):
            image = self.spritesheet.subsurface((x*WIDTH, 0, WIDTH, HEIGHT))
            self.animation.append(image)
        self.image = self.animation[self.total_frames-1]
        self.rect = self.image.get_rect()
        self.frame = self.total_frames-1
        self.opacity = 0
        self.fade_in = True

    def set_color(self, color):
        self.spritesheet.fill(color=pygame.Color(0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
        color.a = 0
        self.spritesheet.fill(color=color, special_flags=pygame.BLEND_RGBA_MAX)

    def fade_color(self, time):
        new_length = 177-red_change_time
        new_time = time-red_change_time
        proportion = new_time/new_length
        if proportion < 0 or proportion > 1:
            return
        r = self.color1.r-(self.color1.r-self.color2.r)*proportion
        g = self.color1.g-(self.color1.g-self.color2.g)*proportion
        b = self.color1.b-(self.color1.b-self.color2.b)*proportion
        #print(r, g, b, proportion)
        self.set_color(pygame.Color(int(r), int(g), int(b)))

    def set_frame(self, frame):
        self.frame = frame
        self.image = self.animation[self.frame]
        self.image.set_alpha(int(self.opacity))

    def next_frame(self):
        if self.frame == 0 or self.frame == self.total_frames-1:
            self.fade_in = not self.fade_in
        next_step = -1 if self.fade_in else 1
        self.frame = (self.frame + next_step) % self.total_frames
        self.image = self.animation[self.frame]
        self.image.set_alpha(int(self.opacity))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

class HeartBG(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.spritesheet = pygame.image.load("assets/heartbg.png")
        self.animation = []
        self.total_frames = 16
        for x in range(self.total_frames):
            image = self.spritesheet.subsurface((x*WIDTH, 0, WIDTH, HEIGHT))
            self.animation.append(image)
        self.image = self.animation[0]
        self.rect = self.image.get_rect()
        self.frame = 6
        self.opacity = 255

    def set_frame(self, frame):
        self.frame = frame
        self.image = self.animation[self.frame]
        self.image.set_alpha(int(self.opacity))

    def next_frame(self):
        self.frame = (self.frame + 1) % self.total_frames
        self.image = self.animation[self.frame]
        self.image.set_alpha(int(self.opacity))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

class Outline(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.spritesheet = pygame.image.load("assets/outline.png")
        self.animation = []
        self.total_frames = 16
        for x in range(self.total_frames):
            image = self.spritesheet.subsurface((x*WIDTH, 0, WIDTH, HEIGHT))
            self.animation.append(image)
        self.image = self.animation[0]
        self.rect = self.image.get_rect()
        self.frame = 6
        self.opacity = 255
        self.fading_red = False

    def set_color(self, color):
        self.spritesheet.fill(color=pygame.Color(0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
        color.a = 0
        self.spritesheet.fill(color=color, special_flags=pygame.BLEND_RGBA_MAX)

    def fade_color(self, time):
        new_length = 177-red_change_time
        new_time = time-red_change_time
        proportion = new_time/new_length
        if proportion < 0 or proportion > 1:
            self.fading_red = False
            return
        r = 255-(255-255)*proportion
        g = 255-(255-0)*proportion
        b = 255-(255-0)*proportion
        #print(r, g, b, proportion)
        self.set_color(pygame.Color(int(r), int(g), int(b)))

    def update(self):
        global dt
        self.opacity -= 2*BPM*dt

    def set_frame(self, frame):
        self.frame = frame
        self.image = self.animation[self.frame]
        #self.spritesheet.fill(color=self.color, special_flags=pygame.BLEND_RGB_ADD)
        #self.image.fill(color=self.color, special_flags=pygame.BLEND_RGB_MULT)
        self.image.set_alpha(int(self.opacity))

    def next_frame(self):
        self.frame = (self.frame + 1) % self.total_frames
        self.image = self.animation[self.frame]
        #self.spritesheet.fill(color=self.color, special_flags=pygame.BLEND_RGB_ADD)
        #self.image.fill(color=self.color, special_flags=pygame.BLEND_RGB_ADD)
        self.image.set_alpha(int(self.opacity))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

class OutlineBG(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.spritesheet = pygame.image.load("assets/outline.png")
        self.animation = []
        self.total_frames = 16
        for x in range(self.total_frames):
            image = self.spritesheet.subsurface((x*WIDTH, 0, WIDTH, HEIGHT))
            self.animation.append(image)
        self.image = self.animation[0]
        self.rect = self.image.get_rect()
        self.frame = 6
        self.opacity = 255

    def set_color(self, color):
        self.spritesheet.fill(color=pygame.Color(0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
        color.a = 0
        self.spritesheet.fill(color=color, special_flags=pygame.BLEND_RGBA_MAX)

    def set_frame(self, frame):
        self.frame = frame
        self.image = self.animation[self.frame]
        #self.spritesheet.fill(color=self.color, special_flags=pygame.BLEND_RGB_ADD)
        #self.image.fill(color=self.color, special_flags=pygame.BLEND_RGB_MULT)
        self.image.set_alpha(int(self.opacity))

    def next_frame(self):
        self.frame = (self.frame + 1) % self.total_frames
        self.image = self.animation[self.frame]
        #self.spritesheet.fill(color=self.color, special_flags=pygame.BLEND_RGB_ADD)
        #self.image.fill(color=self.color, special_flags=pygame.BLEND_RGB_ADD)
        self.image.set_alpha(int(self.opacity))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

class Shadow(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.spritesheet = pygame.image.load("assets/shadow2-dithering.png")
        self.animation = []
        self.total_frames = 16
        for x in range(self.total_frames):
            image = self.spritesheet.subsurface((x*WIDTH, 0, WIDTH, HEIGHT))
            self.animation.append(image)
        self.image = self.animation[0]
        self.rect = self.image.get_rect()
        self.frame = 6
        self.opacity = 0
        self.max_opacity = 0
        self.min_opacity = 1.0
        self.increasing_opacity = False
        # useful in opacity function
        self.halfway = (self.total_frames-1)*0.5

    def set_color(self, color):
        self.spritesheet.fill(color=pygame.Color(0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
        color.a = 0
        self.spritesheet.fill(color=color, special_flags=pygame.BLEND_RGBA_MAX)

    def fade_color(self, time):
        new_length = 177-red_change_time
        new_time = time-red_change_time
        proportion = new_time/new_length
        if proportion < 0 or proportion > 1:
            return
        r = 255-(255-255)*proportion
        g = 255-(255-0)*proportion
        b = 255-(255-0)*proportion
        #print(r, g, b, proportion)
        self.set_color(pygame.Color(int(r), int(g), int(b)))

    def update(self):
        global dt
        if self.max_opacity >= dt:
            self.max_opacity -= self.min_opacity*50*dt

    def set_frame(self, frame):
        self.frame = frame
        self.image = self.animation[self.frame]
        self.image.set_alpha(int(self.opacity))

    def next_frame(self):
        self.frame = (self.frame + 1) % self.total_frames
        self.image = self.animation[self.frame]
        self.image.set_alpha(int(self.opacity))

    def opacity_function(self, x):
        # x belongs to [0, self.total_frames-1]
        #self.half_to_max_linear = self.max_opacity/self.halfway
        self.half_to_max_quadratic = self.max_opacity/self.halfway**2
        # linear
        #return -self.half_to_max_linear*abs(x-self.halfway) + shadow.max_opacity
        # quadratic
        return -self.half_to_max_quadratic*abs((x-self.halfway)**2)*self.min_opacity + shadow.max_opacity

    def draw(self, surface):
        surface.blit(self.image, self.rect)

all_sprites = pygame.sprite.Group()

goniometer = Goniometer()

class ColorGoniometer(pygame.sprite.Sprite):
    def __init__(self, color1, color2):
        super().__init__()
        self.image = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.points = []
        #self.color = pygame.Color(40, 40, 255)
        self.color1 = color1
        self.color2 = color2
        self.color = self.color1
        self.max_scale = goniometer.max_scale * 0.7
        self.scale = 1.0
        self.current_scale = self.max_scale*self.scale

    def set_color(self, color):
        self.color = color

    def fade_color(self, time):
        new_length = 177-red_change_time
        new_time = time-red_change_time
        proportion = new_time/new_length
        if proportion < 0 or proportion > 1:
            return
        r = self.color1.r-(self.color1.r-self.color2.r)*proportion
        g = self.color1.g-(self.color1.g-self.color2.g)*proportion
        b = self.color1.b-(self.color1.b-self.color2.b)*proportion
        #print(r, g, b, proportion)
        self.set_color(pygame.Color(int(r), int(g), int(b)))

    def set_scale(self, scale):
        self.scale = scale
        self.current_scale = self.max_scale*self.scale

    def update(self):
        if (len(self.points) > 2):
            self.image = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(self.image, self.color, self.points, 2)
        self.next_frame()

    def next_frame(self):
        self.points.clear()
        for L, R in zip(goniometer.left, goniometer.right):
            self.points.append(pygame.math.Vector2(-L * self.current_scale + CENTER_X, R * self.current_scale + CENTER_Y))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

color_goniometer = ColorGoniometer(pygame.Color(0, 66, 235), pygame.Color(255, 0, 0))
heartbg = HeartBG()
backdrop = Still("assets/backdrop-dithering.png")
#pulse = Pulse(pygame.Color(24, 0, 108))
pulse = Pulse(pygame.Color(12, 0, 74), pygame.Color(0, 25, 80))
outline = Outline()
outline2 = OutlineBG()
outline2.set_color(pygame.Color(0, 0, 0))
shadow = Shadow()

all_sprites.add(pulse)
all_sprites.add(goniometer)
all_sprites.add(color_goniometer)
all_sprites.add(backdrop)
all_sprites.add(heartbg)
all_sprites.add(shadow)
all_sprites.add(outline2)
all_sprites.add(outline)

def process_message(msg):
    global BPM, time_elapsed
    #sys.stdout.write(f"\rBPM: {BPM}")
    #sys.stdout.flush()
    match msg.type:
        case "note_on":
            match msg.channel:
                case 0:
                    if outline.fading_red:
                        outline.fade_color(time_elapsed)
                        shadow.fade_color(time_elapsed)
                        color_goniometer.fade_color(time_elapsed)
                        pulse.fade_color(time_elapsed)
                    if shadow.increasing_opacity:
                        shadow.min_opacity = 1.0-(time_elapsed - red_change_time)/(file.length - red_change_time)
                    outline.opacity = 255
                    if shadow.max_opacity <= 200:
                        shadow.max_opacity += 30
                case 1:
                    backdrop.update_opacity(int(255*(file.length - time_elapsed)/file.length))
                    heartbg.set_frame(msg.note)
                    outline.set_frame(msg.note)
                    outline2.set_frame(msg.note)
                    shadow.opacity = shadow.opacity_function(msg.note)
                    shadow.set_frame(msg.note)
                case 2:
                    match msg.note:
                        case 50:
                            goniometer.set_scale(1.1)
                            color_goniometer.set_scale(1.1)
                        case 49:
                            goniometer.set_scale(0.9)
                            color_goniometer.set_scale(0.9)
                        case 48:
                            goniometer.set_scale(0.8)
                            color_goniometer.set_scale(0.8)
                        case 47:
                            goniometer.set_scale(0.7)
                            color_goniometer.set_scale(0.7)
                case 3:
                    if (msg.note == 10):
                        outline.fading_red = True
                        shadow.increasing_opacity = True
                        pulse.opacity = 255
                    elif(msg.note == 11):
                        pulse.opacity = 0
                    else:
                        pulse.set_frame(msg.note)
        #case "note_off":
            #match msg.channel:
                #case 2:
                    #goniometer.next_frame()
                    #color_goniometer.next_frame()
        case "set_tempo":
            BPM = mido.tempo2bpm(msg.tempo)

def play_midi():
    global running
    for msg in file.play(meta_messages=True):
        process_message(msg)
    running = False
    pygame.quit()

