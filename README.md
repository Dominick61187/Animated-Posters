# Animated Posters (GitHub + CC:Tweaked)

This project converts an ordinary GIF into a compact JSON animation, uploads that JSON to your public GitHub repository, and lets a CC:Tweaked computer display it on an Advanced Monitor.

## Your configured repository

- GitHub user: `Dominick61187`
- Repository: `Animated-Posters`
- Branch: `main`
- Public download base:
  `https://raw.githubusercontent.com/Dominick61187/Animated-Posters/main/advertisements/`

## 1. GitHub setup (one-time)

1. Create a **public** repository named `Animated-Posters` under `Dominick61187` if you have not already.
2. In GitHub, open **Settings → Developer settings → Personal access tokens → Fine-grained tokens**.
3. Generate a token with:
   - Repository access: **Only select repositories** → `Animated-Posters`
   - Repository permissions → **Contents: Read and write**
4. Copy the token somewhere safe. Do not commit it, paste it into `poster.lua`, or send it to anyone.

The uploader asks for the token privately when it runs. It does not save the token in this project.

## 2. Upload a GIF

1. Install Python 3 if needed: https://www.python.org/downloads/
2. Open this project folder.
3. Put a GIF in `input_gifs`.
4. Run `upload_gif.bat` (Windows), or run:
   `py converter/gif_converter.py`
5. Choose the GIF in the file picker.
6. Enter your GitHub token when prompted.
7. The batch file checks/installs the required Python packages, then opens the converter. The program converts the GIF and uploads `advertisements/<gif-name>.json`.

Example: `input_gifs/welcome.gif` becomes `advertisements/welcome.json`.

The uploader needs internet access and the GitHub token. Python dependencies are installed automatically the first time.

## 3. Put the Lua player in Minecraft

1. Make sure the CC:Tweaked HTTP API is enabled by the world/server configuration.
2. Place an Advanced Computer and connect an Advanced Monitor.
3. On the ComputerCraft computer, create a file named `poster.lua`.
4. Copy the entire contents of `billboard/poster.lua` into it and save.
5. Run `poster welcome` to play `welcome.json`.
   - If you run just `poster`, it tries `poster1.json`.

The monitor resolution does not need to match the converter. The Lua player scales the animation to the connected monitor's character-cell dimensions.

## Notes

- The display uses one monitor character cell per image pixel, with the 16-color ComputerCraft palette. This is deliberately simple and reliable; a later version can use half-block rendering for higher resolution.
- Very large or long GIFs can create large JSON files and may use substantial computer memory. Start with a small GIF.
- GitHub raw-file changes can take a short time to become visible through caching. The player downloads the file when it starts; restart it to fetch a changed poster.
- The repository is public, so uploaded poster animations are public.
