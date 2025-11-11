import mido
import time
import threading
import pygame
from just_playback import Playback
import elements

debug = False

# setup playback and midi file
playback = Playback()
playback.load_file(elements.audio_file)

def play_audio():
    pass
    #playback.play()

# create midi files for each instrument
instrument_files = []
track_count = len(elements.file.tracks)-1
for i in range(track_count):
    track = elements.file.tracks[i+1]
    new_file = mido.MidiFile()
    new_file.ticks_per_beat = elements.file.ticks_per_beat
    new_file.tracks.append(track)
    instrument_files.append(new_file)

scale = 4.0

pygame.init()
screen = pygame.display.set_mode((elements.WIDTH*scale, elements.HEIGHT*scale))
#time.sleep(5)
clock = pygame.time.Clock()

# create threads for each track
midi_thread = threading.Thread(target=elements.play_midi)
thread_playback = threading.Thread(target=play_audio)

thread_playback.start()
midi_thread.start()

WIDTH = elements.WIDTH
HEIGHT = elements.HEIGHT
update_sprites = elements.all_sprites.update
draw_sprites = elements.all_sprites.draw
running = elements.running
fps = elements.fps

# pygame loop
while running:

    elements.time_elapsed = playback.curr_pos
    update_sprites()

    zoom_screen = pygame.Surface((WIDTH, HEIGHT))
    # draw
    #bg_color = calculate_bg_color(time_elapsed)
    zoom_screen.fill(pygame.Color("#000000"))
    draw_sprites(zoom_screen)
    zoom_screen = pygame.transform.scale(zoom_screen, (WIDTH*scale, HEIGHT*scale))
    screen.blit(zoom_screen, (0, 0))

    # debug
    if debug:
        progress = elements.font.render(f"beat = {elements.outline.frame+1}/{elements.outline.total_frames}", False, (255, 255, 255))
        delta = elements.font.render(f"dt = {elements.dt}", False, (255, 255, 255))
        tbpm = elements.font.render(f"bpm = {elements.BPM}", False, (255, 255, 255))
        telaps = elements.font.render(f"time_elapsed = {elements.time_elapsed}", False, (255, 255, 255))
        ppos = elements.font.render(f"curr_pos = {playback.curr_pos}", False, (255, 255, 255))
        screen.blit(progress, (0, 0))
        screen.blit(delta, (0, 30))
        screen.blit(tbpm, (0, 60))
        screen.blit(telaps, (0, 90))
        screen.blit(ppos, (0, 120))

    pygame.display.flip()

    dt = clock.tick(fps) / 1000

thread_playback.join()
midi_thread.join()
