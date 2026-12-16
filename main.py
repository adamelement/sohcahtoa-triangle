"""SohCahToa explorer.

A right triangle sits in the bottom-right half of the window. Drag its two
free corners along their sides; the right angle always stays 90 degrees.
The empty top-left half shows sin, cos and tan, updated as you drag.
The angle θ is kept between 1° and 89°.
The window can be resized or maximised.

Run it on your computer with:  python main.py   (needs pygame: pip install pygame)
It also runs in a web browser when built with pygbag (see README.md).
"""

import asyncio
import math

import pygame

# ---------- settings ----------
START_SIZE = (1100, 700)
PX_PER_UNIT = 50           # 50 pixels on screen = 1 unit of length
RIGHT_MARGIN = 60          # room for the "opposite" label
BOTTOM_MARGIN = 50         # room for the "adjacent" label
EDGE = 20                  # how close the top corner may get to the top edge
LEFT_EDGE = 150            # room left of the angle corner for the θ label
MIN_ANGLE, MAX_ANGLE = 1, 89   # θ stays between these (degrees)
MIN_SIDE = 1               # shortest a leg can be, in pixels
HANDLE_R = 10              # size of the draggable dots
GRAB_R = 22                # how close the mouse must be to grab a dot

BG = (255, 255, 255)
INK = (35, 35, 45)
MUTED = (120, 120, 132)
GRID = (238, 238, 242)
TRACK = (200, 200, 208)
FILL = (240, 244, 250)
OPP = (214, 58, 48)        # opposite = red
ADJ = (36, 104, 214)       # adjacent = blue
HYP = (24, 140, 80)        # hypotenuse = green
ANGLE = (214, 128, 0)      # the angle = orange


def draw_dashed_line(surf, color, start, end, dash=8, gap=6, width=2):
    x1, y1 = start
    x2, y2 = end
    length = math.hypot(x2 - x1, y2 - y1)
    if length == 0:
        return
    dx, dy = (x2 - x1) / length, (y2 - y1) / length
    pos = 0.0
    while pos < length:
        seg_end = min(pos + dash, length)
        pygame.draw.line(surf, color,
                         (x1 + dx * pos, y1 + dy * pos),
                         (x1 + dx * seg_end, y1 + dy * seg_end), width)
        pos += dash + gap


def draw_text(surf, font, text, color, x, y_center):
    """Draw text with its left edge at x, centred on y. Returns the end x."""
    img = font.render(text, True, color)
    surf.blit(img, img.get_rect(midleft=(x, y_center)))
    return x + img.get_width()


def draw_fraction(surf, font, x, y_center, top, top_color, bottom, bottom_color):
    """Draw a stacked fraction (top over a bar over bottom). Returns the end x."""
    top_img = font.render(top, True, top_color)
    bot_img = font.render(bottom, True, bottom_color)
    w = max(top_img.get_width(), bot_img.get_width()) + 12
    cx = x + w / 2
    surf.blit(top_img, top_img.get_rect(midbottom=(cx, y_center - 3)))
    pygame.draw.line(surf, INK, (x, y_center), (x + w, y_center), 2)
    surf.blit(bot_img, bot_img.get_rect(midtop=(cx, y_center + 3)))
    return x + w


TAN_MIN = math.tan(math.radians(MIN_ANGLE))
TAN_MAX = math.tan(math.radians(MAX_ANGLE))


def clamp_opp(opp_px, adj_px):
    """Keep the opposite side in the range that makes θ between 1° and 89°."""
    return max(adj_px * TAN_MIN, min(adj_px * TAN_MAX, opp_px))


def blit_inside(surf, img, rect):
    """Blit, nudged so it stays fully on screen."""
    rect.clamp_ip(surf.get_rect())
    surf.blit(img, rect)


def make_font(names, size):
    """A system font if there is one, else pygame's built-in font (as in a browser)."""
    try:
        return pygame.font.SysFont(names, size)
    except Exception:
        return pygame.font.Font(None, size)


def set_cursor(hand):
    try:
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)
    except Exception:
        pass   # some browsers don't allow changing the cursor


async def main():
    pygame.init()
    screen = pygame.display.set_mode(START_SIZE, pygame.RESIZABLE)
    pygame.display.set_caption("SohCahToa - drag the blue or red dot")
    clock = pygame.time.Clock()

    sans = "dejavusans,arial,helvetica"
    font = make_font(sans, 20)
    font_row = make_font(sans, 26)

    # Leg lengths in pixels. Start as a 3-4-5 triangle.
    adj_px = 4 * PX_PER_UNIT
    opp_px = 3 * PX_PER_UNIT
    dragging = None

    while True:
        screen = pygame.display.get_surface()   # follows resizing and maximising
        W, H = screen.get_size()
        C = (W - RIGHT_MARGIN, H - BOTTOM_MARGIN)   # the right angle (fixed corner)
        max_adj = C[0] - LEFT_EDGE
        max_opp = C[1] - EDGE
        adj_px = max(MIN_SIDE, min(max_adj, adj_px))
        opp_px = max(MIN_SIDE, min(max_opp, opp_px))
        opp_px = clamp_opp(opp_px, adj_px)   # keep θ between 1° and 89° after a resize
        A = (C[0] - adj_px, C[1])   # the angle θ, slides along the bottom
        B = (C[0], C[1] - opp_px)   # the top corner, slides up the right side
        mouse = pygame.mouse.get_pos()

        # ---------- input ----------
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                da, db = math.dist(event.pos, A), math.dist(event.pos, B)
                if min(da, db) <= GRAB_R:
                    dragging = "A" if da <= db else "B"
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = None
            if event.type == pygame.MOUSEMOTION and dragging:
                # Each corner can only move along its own side,
                # so the right angle at C always stays 90 degrees.
                # The angle limits also stop a corner once θ reaches 1° or 89°.
                if dragging == "A":
                    adj_px = max(MIN_SIDE, min(max_adj, C[0] - event.pos[0]))
                    adj_px = min(max(adj_px, opp_px / TAN_MAX), opp_px / TAN_MIN, max_adj)
                else:
                    opp_px = max(MIN_SIDE, min(max_opp, C[1] - event.pos[1]))
                    opp_px = clamp_opp(opp_px, adj_px)

        A = (C[0] - adj_px, C[1])
        B = (C[0], C[1] - opp_px)

        # ---------- the maths ----------
        adj = adj_px / PX_PER_UNIT
        opp = opp_px / PX_PER_UNIT
        hyp = math.hypot(adj, opp)
        theta = math.degrees(math.atan2(opp, adj))

        # ---------- drawing ----------
        screen.fill(BG)
        for gx in range(C[0] % PX_PER_UNIT, W, PX_PER_UNIT):
            pygame.draw.line(screen, GRID, (gx, 0), (gx, H))
        for gy in range(C[1] % PX_PER_UNIT, H, PX_PER_UNIT):
            pygame.draw.line(screen, GRID, (0, gy), (W, gy))

        # tracks the corners slide along
        draw_dashed_line(screen, TRACK, C, (LEFT_EDGE, C[1]))
        draw_dashed_line(screen, TRACK, C, (C[0], EDGE))

        # the triangle
        pygame.draw.polygon(screen, FILL, [A, B, C])
        pygame.draw.line(screen, ADJ, A, C, 4)
        pygame.draw.line(screen, OPP, C, B, 4)
        pygame.draw.line(screen, HYP, A, B, 4)

        # right-angle box at C (shrinks with a tiny triangle)
        s = min(16, adj_px, opp_px)
        if s >= 4:
            pygame.draw.lines(screen, INK, False,
                              [(C[0] - s, C[1]), (C[0] - s, C[1] - s), (C[0], C[1] - s)], 2)

        # angle arc at A (pygame measures arcs anticlockwise, y pointing up)
        r = min(40, adj_px * 0.6)
        if r >= 6:
            pygame.draw.arc(screen, ANGLE, (A[0] - r, A[1] - r, 2 * r, 2 * r),
                            0, math.radians(theta), 3)

        # labels on the triangle
        # θ label: always just left of its corner, so it never jumps sides
        img = font.render(f"θ = {theta:.2f}°", True, ANGLE)
        blit_inside(screen, img, img.get_rect(bottomright=(A[0] - 10, A[1] - 6)))

        img = font.render(f"adjacent = {adj:.2f}", True, ADJ)
        rect = img.get_rect(midtop=((A[0] + C[0]) / 2, C[1] + 12))
        rect.right = min(rect.right, C[0])
        blit_inside(screen, img, rect)

        img = pygame.transform.rotate(font.render(f"opposite = {opp:.2f}", True, OPP), -90)
        blit_inside(screen, img, img.get_rect(midleft=(C[0] + 14, (C[1] + B[1]) / 2)))

        mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
        img = font.render(f"hypotenuse = {hyp:.2f}", True, HYP)
        # always outside the triangle, above the long side (and above the θ label)
        blit_inside(screen, img, img.get_rect(bottomright=(mx - 8, min(my - 8, A[1] - 34))))

        # draggable corners
        for name, P, color in (("A", A, ADJ), ("B", B, OPP)):
            hot = dragging == name or (dragging is None and math.dist(mouse, P) <= GRAB_R)
            pygame.draw.circle(screen, color, P, HANDLE_R + (4 if hot else 0))
            pygame.draw.circle(screen, BG, P, HANDLE_R - 5 + (2 if hot else 0))

        over = dragging or any(math.dist(mouse, P) <= GRAB_R for P in (A, B))
        set_cursor(over)

        # ---------- trig values, in the empty top-left half ----------
        x0 = 36
        rows = [
            ("sin", opp, OPP, hyp, HYP),
            ("cos", adj, ADJ, hyp, HYP),
            ("tan", opp, OPP, adj, ADJ),
        ]
        y = 70
        for label, top, top_col, bottom, bottom_col in rows:
            # e.g. sin(36.87°) = 3.00 / 5.00 = 0.6000
            x = draw_text(screen, font_row, f"{label}(", INK, x0, y)
            x = draw_text(screen, font_row, f"{theta:.2f}°", ANGLE, x, y)
            x = draw_text(screen, font_row, ") = ", INK, x, y)
            x = draw_fraction(screen, font_row, x, y, f"{top:.2f}", top_col,
                              f"{bottom:.2f}", bottom_col)
            draw_text(screen, font_row, f" = {top / bottom:.4f}", INK, x, y)
            y += 80

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)   # lets the browser keep running (pygbag)


asyncio.run(main())
