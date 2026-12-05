# Game screen size

`Graphics Window_Size Window Field` returns an integer dimension or 0 for an
unknown window/field. Fields are Width and Height (SDL window coordinates, as
used by Input mouse coordinates) and Pixel_Width and Pixel_Height (drawable
pixels used by the renderer). Both SDL2 OpenGL backends implement it.

Scale a design canvas from drawable dimensions; convert Input mouse coordinates
by the drawable/window ratio before hit testing on high-DPI displays. This API
does not require ImGui controls. Kingdoms Unknown's Character_Select/Screen
shows the script implementation.
