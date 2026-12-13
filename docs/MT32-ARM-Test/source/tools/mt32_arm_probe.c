// SPDX-License-Identifier: GPL-3.0-or-later
// Offline MT-32 workload probe. No hardware I/O or audio device access.
#define _POSIX_C_SOURCE 200809L
#include "midifile.h"
#include <mt32emu/mt32emu.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

enum { RATE = 44100, BLOCK = 512, MAX_SECONDS = 600 };
static uint64_t costs[RATE * MAX_SECONDS / BLOCK + 2];

static uint64_t now_ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) { perror("clock_gettime"); exit(1); }
    return (uint64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}

static int compare(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
    return (x > y) - (x < y);
}

// mf_event stores the payload without the framing bytes required by Munt.
static uint32_t frame_sysex(uint8_t *dst, const mf_event *e) {
    dst[0] = 0xf0;
    memcpy(dst + 1, e->data, e->length);
    dst[e->length + 1] = 0xf7;
    return (uint32_t)e->length + 2;
}

static void put_le(FILE *out, uint32_t n, int bytes) {
    for (int i = 0; i < bytes; ++i) fputc((n >> (i * 8)) & 255, out);
}

static void header(FILE *out, uint32_t frames) {
    fputs("RIFF", out); put_le(out, frames * 4 + 36, 4);
    fputs("WAVEfmt ", out); put_le(out, 16, 4); put_le(out, 1, 2); put_le(out, 2, 2);
    put_le(out, RATE, 4); put_le(out, RATE * 4, 4); put_le(out, 4, 2); put_le(out, 16, 2);
    fputs("data", out); put_le(out, frames * 4, 4);
}

// With no ROMs, only walk the events and validate packet assembly. In render
// mode, include event scheduling and sample rate conversion in each block.
static int probe(mt32emu_context ctx, const mf_song *song, uint32_t limit, FILE *out) {
    int next = 0, sysex = 0, peak = 0, blocks = 0, over = 0, max_burst = 0;
    uint64_t total = 0;
    mt32emu_bit16s pcm[BLOCK * 2];
    uint8_t packet[UINT16_MAX + 2];
    uint32_t end = song->length < limit ? song->length : limit;
    if (out) header(out, end);
    for (uint32_t start = 0; start < end;) {
        uint32_t frames = end - start > BLOCK ? BLOCK : end - start;
        int before = next;
        uint64_t begin = ctx ? now_ns() : 0;
        while (next < song->count && song->events[next].frame < start + frames) {
            const mf_event *e = &song->events[next++];
            uint32_t ts = ctx ? mt32emu_convert_output_to_synth_timestamp(ctx, e->frame) : 0;
            mt32emu_return_code rc = MT32EMU_RC_OK;
            if (e->status == 0xf0) {
                uint32_t n = frame_sysex(packet, e);
                if (packet[0] != 0xf0 || packet[n-1] != 0xf7 || memcmp(packet+1, e->data, e->length)) return 1;
                sysex++;
                if (ctx) rc = mt32emu_play_sysex_at(ctx, packet, n, ts);
            } else if (ctx) {
                uint32_t msg = e->status | ((uint32_t)e->data1 << 8) | ((uint32_t)e->data2 << 16);
                rc = mt32emu_play_msg_at(ctx, msg, ts);
            }
            if (rc != MT32EMU_RC_OK) {
                fprintf(stderr, "Munt rejected event %d (code %d)\n", next, (int)rc);
                return 1;
            }
        }
        if (next - before > max_burst) max_burst = next - before;
        if (ctx) {
            mt32emu_render_bit16s(ctx, pcm, frames);
            uint64_t cost = now_ns() - begin;
            total += cost;
            costs[blocks++] = cost;
            if (cost > (uint64_t)BLOCK * 1000000000 / RATE) over++;
            for (uint32_t i = 0; i < frames * 2; ++i) {
                int a = abs((int)pcm[i]);
                if (a > peak) peak = a;
                if (out) put_le(out, (uint16_t)pcm[i], 2);
            }
            if (out && ferror(out)) return 1;
        }
        start += frames;
    }
    printf("seconds=%.3f events=%d sysex=%d max_events_in_block=%d\n",
           (double)end / RATE, next, sysex, max_burst);
    if (!ctx) { puts("DRY RUN ONLY. No synthesis or speed measurement."); return 0; }
    if (!blocks) return 1;
    qsort(costs, blocks, sizeof(costs[0]), compare);
    printf("peak=%d blocks=%d mean_ms=%.3f p99_ms=%.3f max_ms=%.3f over_11.61_ms=%d\n",
           peak, blocks, total / (1e6 * blocks), costs[(99 * blocks - 1) / 100] / 1e6,
           costs[blocks - 1] / 1e6, over);
    puts("Offline rendering only. Measure live underruns separately on MiSTer.");
    if (!peak) { fputs("Silent output\n", stderr); return 1; }
    return 0;
}

int main(int argc, char **argv) {
    int dry = argc == 3 && !strcmp(argv[1], "--dry-run");
    if (!dry && (argc < 4 || argc > 6)) {
        fprintf(stderr, "Usage: %s --dry-run song.mid\n"
                "       %s song.mid CONTROL.ROM PCM.ROM [seconds=60] [new.wav]\n", argv[0], argv[0]);
        return 2;
    }
    long seconds = 60;
    if (argc >= 5) {
        char *end;
        seconds = strtol(argv[4], &end, 10);
        if (*end || seconds < 1 || seconds > MAX_SECONDS) return 2;
    }
    char err[200] = {0};
    mf_song song = {0};
    if (!mf_load(argv[dry ? 2 : 1], &song, err, sizeof(err))) {
        fprintf(stderr, "MIDI: %s\n", err);
        return 1;
    }
    printf("Audio Lab ARM probe / libmt32emu %s\n", mt32emu_get_library_version_string());
    mt32emu_report_handler_i handler = {NULL};
    mt32emu_context ctx = mt32emu_create_context(handler, NULL);
    FILE *out = NULL;
    int status = 1;
    if (!ctx) goto done;
    mt32emu_select_renderer_type(ctx, MT32EMU_RT_BIT16S);
    mt32emu_set_stereo_output_samplerate(ctx, RATE);
    mt32emu_set_samplerate_conversion_quality(ctx, MT32EMU_SRCQ_FASTEST);
    if (dry) {
        if (mt32emu_open_synth(ctx) != MT32EMU_RC_MISSING_ROMS) goto done;
        status = probe(NULL, &song, song.length, NULL);
        goto done;
    }
    if (mt32emu_add_rom_file(ctx, argv[2]) != MT32EMU_RC_ADDED_CONTROL_ROM ||
        mt32emu_add_rom_file(ctx, argv[3]) != MT32EMU_RC_ADDED_PCM_ROM ||
        mt32emu_open_synth(ctx) != MT32EMU_RC_OK) {
        fputs("Missing, unsupported or mismatched Control/PCM pair.\n", stderr);
        goto done;
    }
    if (mt32emu_get_actual_stereo_output_samplerate(ctx) != RATE) {
        fputs("44.1 kHz resampler unavailable\n", stderr);
        goto done;
    }
    mt32emu_set_midi_event_queue_size(ctx, 4096);
    if (argc == 6 && !(out = fopen(argv[5], "wbx"))) { perror("new WAV"); goto done; }
    status = probe(ctx, &song, (uint32_t)seconds * RATE, out);
done:
    if (out && fclose(out)) { perror("WAV"); status = 1; }
    if (ctx) mt32emu_free_context(ctx);
    mf_free(&song);
    return status;
}
