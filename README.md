# How to use it

1. Simply run the exe in ```dist/TBT FFB Tool.exe```
2. Press the "Create backup and apply" Button
3. Take your favorite car for a test drive. Is the ffb too strong? Increase the factor. Is it to weak? Reduce the factor. The default factor of 1 is tuned for a MOZA R9 Wheelbase.
4. If you dont like the changes you can always go back and restore a backup of any of your previous/original configurations

# How to contribute

Most importantly we need people to use this tool and give feedback if the overall concept works. Can you really just take tuned FFB sensitivities for one wheelbase and multiply them with a factor to make all cars work on another wheelbase?

Beyond testing feedback, we urgently need to improve the Baseline, which describes the FFB sensitiviy at factor 1. It can be found in ```dist/baseline.json```. If you dont know how to create a pull request on github but want to support on those baseline values, feel free to contact me on discord by posting in the suggestion thread: https://discordapp.com/channels/723091638951608320/1582504903367069887

This project is mainly intended to be a proof of concept, so there is no need for a modern UI. Code pull requests are welcome if the meaningfully improve the methology/process.

# How to build the .exe on your own

1. install uv (https://docs.astral.sh/uv/getting-started/installation/)
2. run ```uv sync```
3. run ```uv run python -m PyInstaller --onefile --windowed --name "RBR FFB Tool" .\src\rbr_ffb_defaults\__init__.py```