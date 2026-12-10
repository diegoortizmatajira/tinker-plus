# Configuration values reference


| Property | Type | Default value | Description |
| -------- | ---- | ------------- | ----------- |
|BACKUP_ARCHIVE_COMMAND|str|7za a -y -m0=lzma2 -mx=9 -mmt8 "{archive}" "{source}"|The command used to create a backup archive of the game files.Use {archive} for the archive path and {source} for the source path.|
|BACKUP_ARCHIVE_NAME_TEMPLATE|str|{game_name} ({steam_game_id}).7z|Template for naming the backup archive files.Use {game_name} for the game name and {steam_game_id} for the Steam game ID.|
|BACKUP_LOCATION|str|None|The location where game files are backed up|
|BACKUP_RESTORE_COMMAND|str|7za x -y -o"{destination}" "{archive}"|The command used to restore game files from the backup archive.Use {archive} for the archive path and {destination} for the destination path.|
|BACKUP_RESTORE_IF_NOT_INSTALLED|bool|False|If enabled, the system will attempt to restore game files from the backup location if they are not found in the expected installation path when launching the game.|
|CONTEXT_COMMAND_AFTER_EXIT|str|None|Command that will be executed after exiting the game.|
|CONTEXT_COMMAND_BEFORE_STARTUP|str|None|Command that will be executed before starting the game.|
|DXVK_NO_HDR|bool|None|Disable HDR reporting|
|ENVIRONMENT_VARIABLES|list|None|A list of additional environment variables to set for the game process. Each entry should be in the format 'KEY=VALUE'.|
|EXTERNAL_TERMINAL_COMMAND_TEMPLATE|list|['ghostty', '-e', '/bin/bash', '-c', '{command} && sleep 5']|Template for launching a command in an external terminal.Use {command} for the launch command.|
|FNA3D_FORCE_DRIVER|str|None|Forces FNA games to use the given graphics driver (e.g. D3D11 to run through DXVK)|
|GAMEMODERUN_ENABLED|bool|False|Enables GameModeRun when set to 'True'.|
|GAMESCOPE_ARGS|str|None|Additional arguments to pass to Gamescope.|
|GAMESCOPE_ENABLED|bool|False|Enables Gamescope when set to 'True'.|
|GAME_CUSTOM_ARGS|str|None|Allows specifying additional arguments for the game executable.|
|GAME_CUSTOM_CWD|str|None|Allows specifying a custom working directory for the game executable.|
|GAME_CUSTOM_EXE|str|None|Allows specifying the main game executable to run.|
|GAME_RUN_FORKS_ONLY|bool|False|If set to 'True', only the forked commands will be executed, skipping the main game command.|
|GAME_RUN_WITH_SCRIPT|bool|True|If set to 'True', commands will be executed through a temporary script to ensure proper sequencing and environment setup.|
|GENERAL_LOG_INDIVIDUAL_EXE|bool|False|If set to True, logs each individual executable that is run in is own file.|
|GUI_AUTORUN_TIMEOUT|int|3|Time in seconds before the GUI automatically starts the last launched game. Set to 0 to disable.|
|GUI_CLOSE_AFTER_RUNNING_GAME|bool|True|If true, closes the GUI after launching a game|
|GUI_SHOW_UI|bool|True|If true, shows the GUI on startup|
|HOST_LC_ALL|str|None|Override the system locale for the game (e.g. 'ja_JP.UTF-8'). Use this instead of LC_ALL.|
|LINK_CUSTOM_DESTINATION|str|None|If provided, links to a custom destination folder in the prefix|
|LINK_CUSTOM_SOURCE|str|None|If provided, links a custom source folder to the prefix|
|LINK_PUBLIC_USER_FOLDER|str|None|If provided links the public user folder to the given location|
|LINK_SHOULD_BACKUP_FOLDERS|bool|True|If true, backups the user folders before linking them|
|LINK_STEAM_USER_FOLDER|str|None|If provided links the steam user folder to the given location|
|MANGOHUD_CONFIG|str|None|Configuration string for MangoHUD.|
|MANGOHUD_ENABLED|bool|False|Enables MangoHUD when set to 'True'.|
|PREFIX_CUSTOM_PATH|str|None|Allows selection of a specific prefix.|
|PROTON_CMDLINE_APPEND|list|None|A list of arguments Proton appends to the game command line, one per entry.|
|PROTON_DISABLE_NVAPI|bool|None|Disable Proton support for Nvidia's NVAPI GPU and DLSS (in Proton 9 or later)|
|PROTON_DLSS_INDICATOR|bool|None|Enables an on-screen indicator when DLSS is active in Proton games.|
|PROTON_DLSS_UPGRADE|str|None|Downloads newer nvngx_dlss DLLs. Use '1' for the default version or a version such as '310.2'.|
|PROTON_DXVK_D3D8|bool|None|Enable DXVK's D3D8 support. Not needed in GE-Proton 11-14 or later, where d8vk is the default (see PROTON_NO_D8VK to turn it off).|
|PROTON_ENABLE_HDR|bool|None|Enable HDR support in Proton. GE-Proton 11-9 or later no longer needs it; see also PROTON_FORCE_HDR and DXVK_NO_HDR.|
|PROTON_ENABLE_NVAPI|bool|None|Enables Proton support for Nvidia's NVAPI GPU and DLSS (in Proton 8 or earlier)|
|PROTON_ENABLE_WAYLAND|bool|None|Enable Wayland support in Proton|
|PROTON_ENABLE_WINEBTH|bool|None|Enable Bluetooth LE support (requires BlueZ)|
|PROTON_FORCE_HDR|bool|None|Report HDR support on every output of the Wine Wayland driver|
|PROTON_FORCE_LARGE_ADDRESS_AWARE|bool|None|Force Wine to enable the LARGE_ADDRESS_AWARE flag|
|PROTON_FSR4_INDICATOR|bool|None|Enables an on-screen indicator when FSR 4 is active in Proton games.|
|PROTON_FSR4_UPGRADE|str|None|Downloads and uses the FSR 4 DLL (amdxcffx64.dll). Use '1' for the default version, a version such as '4.1.1', or an absolute path to a DLL.|
|PROTON_HEAP_DELAY_FREE|bool|None|Delay some memory frees to work around use-after-free bugs in games|
|PROTON_HIDE_NVIDIA_GPU|bool|None|Proton hide Nvidia GPU|
|PROTON_LOG|bool|None|Enables proton logging when set to 'True'.|
|PROTON_NATIVE_VULKAN_LOADER|bool|None|Uses the Vulkan loader bundled with the game. Breaks VR, but some games need it.|
|PROTON_NO_D3D10|bool|None|Disable d3d10.dll and dxgi.dll, for D3D10 games which can fall back to and run better with D3D9|
|PROTON_NO_D3D11|bool|None|Disable d3d11.dll, for D3D11 games which can fall back to and run better with D3D9|
|PROTON_NO_D3D12|bool|None|Disable the D3D12 implementation|
|PROTON_NO_D3D9|bool|None|Disable the D3D9 implementation|
|PROTON_NO_D7VK|bool|None|Use Wine's ddraw instead of D7VK for 32-bit Direct3D 7/6/5/3 games (D7VK is the default)|
|PROTON_NO_D8VK|bool|None|Use wined3d instead of d8vk for Direct3D 8 games (d8vk is the default)|
|PROTON_NO_ESYNC|bool|None|Do not use eventfd-based in-process synchronization primitives. Obsolete in Proton 11.0; use PROTON_NO_NTSYNC / PROTON_NO_FSYNC instead.|
|PROTON_NO_FSYNC|bool|None|Do not use futex-based in-process synchronization primitives|
|PROTON_NO_NTSYNC|bool|None|Do not use ntsync-based in-process synchronization primitives (ntsync is the default in Proton 11)|
|PROTON_NO_WRITE_WATCH|bool|None|Disable ntdll memory write watches|
|PROTON_OLD_GL_STRING|bool|None|Limit the GL extension string length, needed by some old games|
|PROTON_PREFER_SDL|bool|None|Expose SDL video driver along with Hidraw (Can fix input issues in some games)|
|PROTON_PRELOAD_DLLS|str|None|Loads the listed DLLs before the process starts, for mods. An 'app.exe=' prefix scopes an entry to one executable. Not for games with anti-cheat.|
|PROTON_SET_GAME_DRIVE|bool|None|Create an S: drive pointing to the game's Steam library|
|PROTON_SONY_DUALSENSE_AS_DUALSHOCK4|bool|None|Expose a DualSense controller as a DualShock 4 v2. Set it to False to override a per-game default.|
|PROTON_USE_WINED3D|bool|None|Use OpenGL-based WineD3D instead of Vulkan-based DXVK for D3D11, D3D10 and D3D9|
|PROTON_USE_WOW64|bool|None|Enable Proton WoW64 (32-bit Wine prefix) support|
|PROTON_USE_XALIA|bool|None|Enable Xalia, a gamepad UI for some launchers. Leave unset for Proton's dynamic default.|
|PROTON_VERSION|str|None|Defines which proton version to use.|
|PROTON_VKD3D_BINDLESS_TB|bool|None|Adds force_bindless_texel_buffer to VKD3D_CONFIG|
|PROTON_VKD3D_FL12|bool|None|Forces the Direct3D 12 feature level to 12, for games that require it|
|SDL_VIDEODRIVER|str|None|Simple DirectMedia Layer (SDL) video driver to use.|
|STEAM_DEFAULT_REAPER_COMMAND|str|ubuntu12_32/reaper|Specifies the default command to use for Steam Reaper if none is set.|
|STEAM_DEFAULT_SNIPER_COMMAND|str|steamapps/common/SteamLinuxRuntime_sniper/_v2-entry-point --verb=waitforexitandrun|Specifies the default command to use for Steam Sniper if none is set.|
|STEAM_DEFAULT_WRAPPER_COMMAND|str|ubuntu12_32/steam-launch-wrapper|Specifies the default command to use for the Steam wrapper if none is set.|
|STEAM_USE_REAPER|bool|True|Enables the use of Reaper for Steam games when set to 'True'.|
|STEAM_USE_SNIPER|bool|True|Enables the use of Sniper for Steam games when set to 'True'.|
|STEAM_USE_WRAPPER|bool|False|Enables the use of Steam wrapper for Steam games when set to 'True'.|
|TRAINER_AS_DEBUGGER|bool|True|Allows running the trainer as a debugger for the game process.|
|TRAINER_CHEAT_ENGINE_EXE|str|None|Specifies the path to the Cheat Engine executable.|
|TRAINER_CHEAT_ENGINE_FILE|str|None|Specifies the path to the Cheat Engine file to load.|
|TRAINER_CHEAT_ENGINE_RUN_WITHOUT_FILE|bool|False|Specifies whether to run Cheat Engine without loading a specific file.|
|TRAINER_CUSTOM_ARGS|str|None|Allows providing custom args to the trainer program.|
|TRAINER_CUSTOM_EXE|str|None|Allows selection of a specific trainer excecutable program.|
|TRAINER_ENABLED|bool|True|Enables custom trainer launching.|
|TRAINER_WEMOD_ENABLED|bool|False|Enables WeMod integration for trainer launching.|
|TRAINER_WEMOD_EXE|str|None|Specifies the path to the WeMod executable.|
|TRAINER_WEMOD_GAMEID|str|None|Specifies the WeMod game ID for the target game.|
|TRAINER_WEMOD_OPEN_WITHOUT_GAMEID|bool|False|Specifies whether to open WeMod without a specific game ID.|
|TRAINER_WEMOD_WINETRICKS_REQUIREMENTS|list|['dotnet48', 'dotnetdesktop6']|Specifies the Winetricks requirements for WeMod integration.|
|UMU_RUN_BINARY|str|umu-run|Specifies the file path to the Umu Launcher executable.|
|UMU_RUN_ENABLED|bool|False|Enables the Umu runner for supported applications when set to 'True'.|
|UMU_RUN_USE_STEAM_PREFIX|bool|True|If enabled, Umu will utilize the Steam prefix for launching games.|
|WINETRICKS|list|[]|Specifies a list of winetricks packages to install (comma separated).|
|WINETRICKS_RUN|bool|True|Specifies if winetricks should be run (true/false).|
|WINE_DISABLE_EXE_ASLR|bool|None|Disable address space layout randomization for executable images only|
|WINE_DISABLE_VULKAN_OPWR|bool|None|Disable Vulkan other-process window rendering, which can cause issues on Wayland|
|WINE_DLLOVERRIDES|str|None|Specifies custom DLL overrides for Wine. The value should be a semicolon-separated list of DLL names and their override settings (e.g., 'dll1,native;dll2,builtin').|
|WINE_DO_NOT_CREATE_DXGI_DEVICE_MANAGER|bool|None|Workaround for video playback issues caused by incomplete IMFDXGIDeviceManager support|
|WINE_FULLSCREEN_FSR|bool|None|Enables Fullscreen FSR (FidelityFX Super Resolution) mode in Wine|
|WINE_FULLSCREEN_FSR_CUSTOM_MODE|str|None|Sets a custom Fullscreen FSR mode for Wine when 'custom' is selected in the Fullscreen FSR Mode setting. The value should be a resolution scale factor (e.g., '1.5' for 150% scaling).|
|WINE_FULLSCREEN_FSR_MODE|str|None|Sets the Fullscreen FSR mode for Wine.|
|WINE_FULLSCREEN_FSR_STRENGTH|str|None|Fullscreen FSR sharpening, from 0 (sharpest) to 5. GE-Proton defaults to 2.|
|WINE_FULLSCREEN_INTEGER_SCALING|bool|None|Enable integer scaling mode in fullscreen (useful for pixel-art games)|
|WINE_USE_KWIN_HACKS|bool|None|Enable KDE windowing workarounds (needed for KDE older than 6.4 on Wayland or older than 6.6 on X11)|
|WINE_WINDOWS_VERSION|str|None|Specifies the Windows version that Wine should emulate. Common values include 'win7', 'win10', etc.|
