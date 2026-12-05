# Any newly pressed key or controller button

After `Input Update Default`, `(Input Any_Pressed)` returns 1 if a keyboard key
or an opened controller's digital button became pressed in that update; otherwise
0. Mouse buttons and analog axes are excluded. No per-key bindings are required.
Calling it multiple times in the same update returns the same result.

Game/GUI focus suppression applies. F1 and a reserved controller Back button
remain focus controls; Alt and Alt+Enter are excluded to preserve the fullscreen
shortcut. Bind Back to a game callback to make it available as an ordinary button.
Use `Input Open_Controller -1` for automatic controller discovery and hotplug.

Held input does not count as a new press. All keyboard states are tracked even
before bindings are installed, so adding selection-screen bindings after title
activation does not reinterpret the held activation key as another press.
