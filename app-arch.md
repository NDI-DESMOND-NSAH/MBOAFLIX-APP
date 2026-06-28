---
name: Cameroon Cultural Explorer app architecture
description: Screen flow and key design decisions for main.py
---
Screen flow:
  display_home() [public, pre-login]
    → display_signup() [tkinter Toplevel]
    → login_screen() [tkinter Toplevel, animated GIF]
    → displaying_Home() [authenticated, home.gif + MBOA logo]
    → open_region_screen(region_key) [one of 7 regions]
    → open_info_screen(info_key, back_fn) [24 topics]

Key globals: _active_chart, _active_widgets, _logo_angle, _logo_pen, _star_pen
Clean-up: _destroy_all() must be called before every screen transition
Chart: figsize=(3.2,1.9), placed at tkinter x=888,y=38,w=478,h=155 (top-right, above card zones)
Ticker: dark bar at y=742,h=26 (always bottom)
Logo: draw_mboa_logo(cx=0,cy=315) + _animate_logo() via ontimer(45ms)

**Why:** turtle is a singleton screen - all tkinter widgets must be tracked in _active_widgets and destroyed on screen.clear(). Multiple displaying_Home() defs only keep last one in Python.

**How to apply:** Always call _destroy_all() before screen.clear() + screen.bgpic(). Use _track() for every new tkinter widget. Never call turtle.done() inside callbacks.
