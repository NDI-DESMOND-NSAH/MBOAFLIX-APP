---
name: GIF conversion rule for turtle
description: All image assets used with turtle bgpic/addshape must be true GIF format
---
turtle.Screen().bgpic() and screen.addshape() only accept true GIF files (format=GIF).
PNG files named .gif still cause TclError. Must convert with Pillow:
  img = Image.open(src).convert("RGBA").convert("P", palette=Image.ADAPTIVE, colors=256)
  img.save(dst, format="GIF")

**Why:** Tkinter's PhotoImage only supports true GIF for turtle shapes. Any other format causes TclError at runtime.

**How to apply:** Before adding any new image asset, verify with `file` command it is "GIF image data". If PNG, convert first.
