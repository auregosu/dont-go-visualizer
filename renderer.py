import mido
import collections
import mido
import subprocess
import threading
import elements
import os
import sys
import pygame

debug = False

output_directory = "frames"
os.makedirs(output_directory, exist_ok=True)

ffmpeg_cmd = [
    'ffmpeg',
    '-y',  # overwrite output file if exists
    '-framerate', str(elements.fps),  # frames per second
    '-i', os.path.join(output_directory, "frame_%05d.bmp"),  # input from stdin
    '-i', 'assets/dont-go-remake8.mp3', # input audio
    # video encoding
    #'-vf', "scale=1440:1080:flags=neghbor",
    '-c:v', 'libx264',
    '-preset', 'ultrafast',
    '-crf', '0',
    '-pix_fmt', 'yuv444p',
    '-vsync', 'cfr',
    # audio encoding
    '-c:a', 'libmp3lame',
    '-b:a', '192k',
    'output.mp4'
]

def render():
    process_message = elements.process_message
    update_sprites = elements.all_sprites.update
    draw_sprites = elements.all_sprites.draw
    file_length = elements.file.length
    dt = elements.dt
    dt_half = dt / 2
    fps = elements.fps
    total_fps = fps*file_length
    font = elements.font

    # setup rendering
    # Default tempo (120 bpm, 500,000 microseconds per beat)
    current_tempo = 500000
    ticks_per_beat = elements.file.ticks_per_beat

    # track current tick and absolute time in seconds
    tick_time = 0
    absolute_time = 0

    # store events with real-time position
    events_timestamps = collections.deque()
    events_timestamps.append(-1)
    events_messages = collections.deque()
    events_messages.append([])

    for msg in mido.merge_tracks(elements.file.tracks):
        # Advance by this message's delta-time (in ticks and seconds)
        tick_time += msg.time
        delta_seconds = mido.tick2second(msg.time, ticks_per_beat, current_tempo)
        absolute_time += delta_seconds

        # If tempo changes, update tempo AFTER processing its time position
        if msg.type == "set_tempo":
            current_tempo = msg.tempo

        if events_timestamps[-1] == absolute_time:
            events_messages[-1].append(msg)
        else:
            events_timestamps.append(absolute_time)
            events_messages.append([msg])

    pygame.init()
    screen = pygame.Surface((elements.WIDTH, elements.HEIGHT))

    # sequentially go through every frame and process the image
    # simulate stepping through time slices
    current_time = 0
    events_timestamps.popleft()
    events_messages.popleft()
    current_event_batch = (events_timestamps.popleft(), events_messages.popleft())
    frame_count = 0
    clock = pygame.time.Clock()
    rendering_dt = dt

    if debug:
        batch_strings = []

    while len(events_timestamps) > 0: # doesn't work dunno why
    #while current_time <= elements.file.length:
        # get all messages in this time window
        messages_this_frame = None
        # if we got to the next event batch and the difference is neglegible
        if current_event_batch[0] - current_time <= dt_half:
            messages_this_frame = current_event_batch[1]
            current_event_batch = (events_timestamps.popleft(), events_messages.popleft())
            #batch_strings = []
            #for event in current_event_batch[1]:
            #    batch_strings.append(str(event))

        # process messages
        if messages_this_frame != None:
            for msg in messages_this_frame:
                process_message(msg)

        elements.time_elapsed = current_time
        screen.fill("#000000")

        update_sprites()
        draw_sprites(screen)

        # debug
        if debug:
            progress = font.render(f"beat = {elements.outline.frame+1}/{elements.outline.total_frames}", False, (255, 255, 255))
            tbpm = font.render(f"bpm = {elements.BPM}", False, (255, 255, 255))
            telaps = font.render(f"time_elapsed = {current_time}", False, (255, 255, 255))
            batch_len = font.render(f"batch length = {len(current_event_batch[1])}", False, (255, 255, 255))
            batch_time = font.render(f"batch timestamp = {current_event_batch[0]}", False, (255, 255, 255))
            screen.blit(progress, (0, 0))
            screen.blit(tbpm, (0, 10))
            screen.blit(telaps, (0, 20))
            screen.blit(batch_len, (0, 30))
            screen.blit(batch_time, (0, 40))
            for i in range(len(batch_strings)):
                screen.blit(font.render(batch_strings[i], False, (255, 255, 255)), (0, 50 + i*10))

        #frame = pygame.image.tostring(screen, "RGB")
        #surf = pygame.image.fromstring(frame, screen.get_size(), "RGB")
        #zoom_screen = pygame.Surface((1440, 1080))
        #zoom_screen.blit(screen, (0, 0))
        #zoom_screen = pygame.transform.scale(zoom_screen, (1440, 1080))
        frame_path = os.path.join(output_directory, f"frame_{frame_count:05d}.bmp")
        pygame.image.save(screen, frame_path)
        #pygame.image.save(zoom_screen, frame_path)
        frame_count += 1
        sys.stdout.write(f"\rFrame progress {100*frame_count/(total_fps):.1f}% - Events left {len(events_timestamps)} - Speed {1000*dt/rendering_dt:.3f}x")
        sys.stdout.flush()

        # advance to next time frame
        current_time += dt
        rendering_dt = clock.tick() + 1
    pygame.quit()

render()
subprocess.run(ffmpeg_cmd)
