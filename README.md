# sohcahtoa-triangle

An interactive right triangle for learning SOH CAH TOA, written in Python with pygame.

- Drag the blue dot along the bottom and the red dot up and down the right side. The right angle always stays 90°.
- The side lengths (opposite, adjacent, hypotenuse) and the angle θ update as you drag.
- The top-left of the screen shows sin, cos and tan of θ as fractions of the side lengths, with the answer to 4 decimal places.
- θ is kept between 1° and 89°.
- The window can be resized or maximised.

## Run it

You need Python 3 and pygame. Install pygame once:

```bash
pip install pygame
```

Then run:

```bash
python sohcahtoa.py
```

Press Esc or close the window to quit.
