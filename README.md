# Offline RFID Music Player

## Summary of This Project

This project turns RFID tags into physical album and playlist selectors for an offline Raspberry Pi music system.

The Raspberry Pi reads RFID tags, looks up the tag in a SQLite database, creates or refreshes an album `tracklist.txt`, and plays MP3/FLAC local files through mpv. Physical controls provide play/pause, next, previous, shuffle, shuffle-status indication, and potentiometer volume control.

The core player and hardware controls have been tested together. MP3 and FLAC playback, RFID switching, all four buttons, the shuffle LED, the potentiometer, playlist looping, and systemd startup have been verified during development.

This is deliberately a local-media player. It does not support CD playback or a display. Jellyfin/Plex integration is a future possibility, not a current feature.

## Who This Project Is Best Suited For

This project is a good fit if you:

- Want to move away from Spotify or another recurring streaming subscription as your main listening interface.
- Already own or legally obtain local MP3/FLAC files.
- Want a physical object or card to trigger an album or playlist.
- Enjoy Raspberry Pi Linux, GPIO wiring, soldering, and a self-contained home audio project.
- Are comfortable testing hardware one component at a time.

This project is less suitable if you need phone/app control, streaming-account integration, automatic internet metadata, or a graphical display.

## Things You Need for This Project

### Music Files

Supply the local music yourself. You can obtain it by:

- Ripping CDs you own.
- Downloading tracks you are legally entitled to use.
- Exporting files from an existing local library or legitimate download source.

Place each album in a separate directory. For example:

```text
/home/neonkon/Music/Mac Miller - Circles
/home/neonkon/Music/mac-miller-swimming
```

The tracklist generator supports MP3, FLAC, M4A, WAV, and OGG files.

### Bill of Materials

#### Components

| Item | Quantity | Purpose | Reference |
|---|---:|---|---|
| Raspberry Pi 3B | 1 | Runs the player, RFID reader, controls, SQLite database, and MPV | [Raspberry Pi 3B](https://www.raspberrypi.com/products/raspberry-pi-3-model-b/) |
| MFRC522/RC522 RFID reader | 1 | Reads RFID tag IDs over SPI | [Amazon.ca search](https://www.amazon.ca/s?k=MFRC522+RC522+RFID+reader) |
| Normally-open momentary buttons | 4 | Play/pause, next, previous, and shuffle | [Amazon.ca search](https://www.amazon.ca/s?k=normally+open+momentary+push+button) |
| Shuffle-status LED | 1 | Indicates whether shuffle is enabled | [Amazon.ca search](https://www.amazon.ca/s?k=3mm+LED+resistor+kit) |
| LED resistor | 1 | Limits shuffle LED current to a safe GPIO-compatible level | [Amazon.ca search](https://www.amazon.ca/s?k=through-hole+resistor+kit) |
| PCF8591 I2C ADC module | 1 | Reads the potentiometer position with AIN0 | [Amazon.ca search](https://www.amazon.ca/s?k=PCF8591+I2C+ADC+module) |
| 10 kΩ-style audio potentiometer | 1 | Controls MPV software volume | [Amazon.ca search](https://www.amazon.ca/s?k=10k+audio+potentiometer) |
| HiFi DAC HAT | 1 | PCM5122/HiFi audio output through RCA or headphone output | [InnoMaker HiFi DAC HAT](https://www.amazon.ca/dp/B07D13QWV9?ref=ppx_yo2ov_dt_b_fed_asin_title) |
| 40-pin GPIO terminal breakout HAT | 1 | Exposes GPIO, 3.3 V, 5 V, GND, and status LEDs through screw terminals | [RPi GPIO breakout HAT](https://www.amazon.ca/dp/B08RDYDG6X) |
| Snappable solderable breadboards | 1 or more | Creates solderable power-distribution sections for a permanent breadboard-style build | [BusBoard SB5](https://www.amazon.ca/dp/B01FL0CYRU) |
| Male/female jumper wires and GPIO ribbon cable | 1 set | Connects modules and exposes Pi GPIO terminals during assembly | [Amazon.ca search](https://www.amazon.ca/s?k=GPIO+ribbon+cable+jumper+wire+kit) |
| Powered speakers or amplifier | 1 | Converts the DAC audio output to audible sound | [Amazon.ca search](https://www.amazon.ca/s?k=powered+bookshelf+speakers) |
| RCA or 3.5 mm audio cable | 1 | Carries audio from the DAC to speakers or amplifier | [Amazon.ca search](https://www.amazon.ca/s?k=RCA+audio+cable+3.5mm) |
| MicroSD card | 1 | Holds Raspberry Pi OS, project code, SQLite, logs, and music | [Raspberry Pi approved SD cards](https://www.raspberrypi.com/products/) |
| Raspberry Pi 5 V power supply | 1 | Supplies the Pi according to its recommended current requirement | [Raspberry Pi power supplies](https://www.raspberrypi.com/products/) |
| Enclosure | 1 | Protects the Pi, breakout board, DAC, wiring, controls, and buttons | [Amazon.ca search](https://www.amazon.ca/s?k=Raspberry+Pi+3+enclosure) |
| Standoffs and mounting hardware | 1 set | Separates and mechanically supports stacked boards and enclosure components | [Amazon.ca search](https://www.amazon.ca/s?k=Raspberry+Pi+standoff+kit) |
| Ventilation hardware | As needed | Keeps the Pi and DAC within safe operating temperatures | [Amazon.ca search](https://www.amazon.ca/s?k=Raspberry+Pi+heatsink+fan) |
| Wire strain relief | As needed | Reduces stress on solder joints and module connectors | [Amazon.ca search](https://www.amazon.ca/s?k=wire+strain+relief+cable+gland) |

#### Equipment

| Item | Purpose | Reference |
|---|---|---|
| Helping-hand soldering station | Holds and magnifies parts during soldering | [ZEMBSOYA soldering station](https://www.amazon.ca/dp/B0GYS8CV3F) |
| Soldering iron and solder | Creates permanent electrical connections | [Amazon.ca search](https://www.amazon.ca/s?k=soldering+iron+solder+kit) |
| Wire strippers/cutters | Prepares jumper, module, and panel wires | [Amazon.ca search](https://www.amazon.ca/s?k=wire+stripper+cutter+kit) |
| Multimeter | Checks continuity, supply voltage, ground, and short circuits | [Amazon.ca search](https://www.amazon.ca/s?k=digital+multimeter) |
| Screwdriver set | Installs the Pi, breakout board, DAC, and enclosure hardware | [Amazon.ca search](https://www.amazon.ca/s?k=precision+screwdriver+set) |
| Computer with SSH | Runs software setup and serves as the build terminal | [OpenSSH](https://www.openssh.com/) |
| Raspberry Pi OS Lite | Operating system for the player | [Raspberry Pi OS](https://www.raspberrypi.com/software/) |
| Python 3 virtual environment | Isolates project Python dependencies | [Python](https://www.python.org/) |
| MPV | Plays MP3 and FLAC audio through the DAC | [MPV](https://mpv.io/) |
| SQLite 3 | Stores and inspects RFID tag-to-album mappings | [SQLite](https://www.sqlite.org/) |

## Recommended Flow for Building This Project

Build and validate in stages so wiring faults remain easy to isolate.

### 1. Test each component on a breadboard

- Verify that the Raspberry Pi boots.
- Test RC522 SPI tag reads.
- Test each button independently.
- Test I2C and potentiometer values.
- Test the shuffle LED.
- Test MP3 and FLAC playback through the DAC.

### 2. Test the full system on a breadboard

- Scan one mapped tag.
- Verify Play/Pause, Next, Previous, and Shuffle.
- Verify that shuffle and the shuffle LED agree.
- Turn the potentiometer and verify volume changes.
- Scan another mapped tag and verify album switching.
- Verify that the playlist loops after the final track.

### 3. Test each component after soldering

- Work on one subsystem at a time.
- Repeat the same standalone test used during breadboard assembly.
- Check polarity, continuity, GND, 3.3 V, 5 V, and the exact module pinout before applying power.

### 4. Test the full system after soldering

- Start the player manually before enabling systemd.
- Confirm shutdown cleanup and that no orphan mpv processes remain.
- Confirm systemd starts the player after reboot.
- Verify buttons, LED, volume, RFIDs, and album switching work unattended.

## Wiring Guide for Breadboard

Use the 40-pin breakout/ribbon setup to keep GPIO labels visible.

- RC522 power: 3.3 V and GND only.
- RC522 SDA/SS: BCM GPIO 8 / physical pin 24.
- RC522 SCK: BCM GPIO 11 / physical pin 23.
- RC522 MOSI: BCM GPIO 10 / physical pin 19.
- RC522 MISO: BCM GPIO 9 / physical pin 21.
- RC522 RST: BCM GPIO 25 / physical pin 22.
- Buttons: one terminal to GND and the other to its configured GPIO.
- Shuffle LED: GPIO 27 / physical pin 13 through an appropriate resistor.
- PCF8591 SDA: BCM GPIO 2 / physical pin 3.
- PCF8591 SCL: BCM GPIO 3 / physical pin 5.
- PCF8591 AIN0: potentiometer center/wiper; verify VCC/GND polarity on the exact module.

Standalone component tests:

- [RFID quick test](sandbox/test_rfid_quick.py)
- [Button test](sandbox/test_buttons.py)
- [Potentiometer test](sandbox/test_potentiometer.py)
- [Button and LED integration test](sandbox/test_button_led_integration.py)

## Wiring Guide for Soldering

- Power down the Pi and disconnect all power sources before soldering.
- Use snappable solderable breadboards for shared 3.3 V, 5 V, and GND wiring and keep those rails physically separate.
- Use the GPIO terminal breakout HAT to expose the Pi GPIO terminals cleanly; it is also useful for inspection and maintenance.
- Match signals by BCM GPIO and physical pin number. Do not confuse RC522 `SDA/SS` with I2C `SDA`.
- Label GND, 3.3 V, 5 V, SPI, I2C, and signal wires consistently.
- Add strain relief and locking connectors where possible.
- Verify continuity and shorts before installing the DAC or applying power.

## How the Code Works

The normal runtime is `src/multi_tag_rfid_playlist_controls.py`:

```text
RFID tag
  -> multi_tag_rfid_playlist_controls.py
  -> rfid_library.py tag lookup
  -> album directory + tracklist.txt
  -> rfid_playlist_controls.py
  -> mpv through /tmp/rfid-mpv.sock
  -> HiFi DAC / powered speakers
```

### Source Modules

- `src/multi_tag_rfid_playlist_controls.py`: Main executable. Initializes the RC522, waits for tags continuously, switches album sessions, and cleans up hardware on exit.
- `src/rfid_library.py`: SQLite library operations. Normalizes decimal/hex tag IDs, registers tags to album directories, creates tracklists, and refreshes stale tracklists.
- `src/album_tracklist.py`: Discovers supported MP3/FLAC/M4A/WAV/OGG files and orders tracks using metadata track numbers, then filename fallback.
- `src/rfid_playlist_controls.py`: Starts MPV, initializes buttons/LED/potentiometer hardware, and owns the active player session.
- `src/mpv_button_controller.py`: Sends newline-delimited JSON IPC commands to the running MPV process over a Unix socket.
- `src/button_handler.py`: Polls BCM GPIO pins for active-low button presses and applies debouncing.
- `src/led_handler.py`: Registers and controls named LEDs; currently used for shuffle state.
- `src/potentiometer_handler.py`: Polls the PCF8591 over I2C and converts ADC values to 0-100% volume callbacks.

### Configuration and Data

- `config/gpio_config.py`: Source of GPIO BCM pins, physical BOARD pin equivalents, I2C address/bus, and shuffle LED pin.
- `config/database_config.py`: Path and schema constants for SQLite data.
- `config/logging_config.py`: 2 MB rotating log file settings with 5 backups.
- `data/rfid_library.db`: Runtime SQLite database containing content paths and tag mappings. It is local Pi state and should be backed up before replacement or reimage work.

### Tests and Diagnostics

- `tests/`: Automated software regression tests that run without requiring physical hardware for mocked/tested behavior.
- `sandbox/`: Raspberry Pi hardware diagnostics. Run these individually before the main player when testing or debugging components.
- `docs/`: Public setup, architecture, and pinout documentation.
- `systemd/rfid-player.service`: Optional boot-time launcher for the main Python executable.
- `hardware/`: Breadboard and soldering layout notes.

### How Subfolders Are Used

- Use `src/` for application code only.
- Use `config/` for shared hardware/database/logging settings.
- Use `sandbox/` for hardware testing or temporary experiments, not boot-time execution.
- Use `tests/` for repeatable software tests.
- Use `docs/` for build and maintenance instructions.
- Use `systemd/` for the installed service unit.
- Use `data/` for runtime SQLite state and local database backups.

## Python and System Dependencies

Python packages:

```text
mfrc522==0.0.7
RPi.GPIO==0.7.0
smbus-cffi
mutagen==1.46.0
```

Install the Python packages in the virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

System packages/tools used by the project:

```bash
sudo apt update
sudo apt install mpv sqlite3 python3-venv python3-dev python3-rpi.gpio unzip
```

Enable interfaces before testing hardware:

```bash
sudo raspi-config nonint do_spi 0
sudo raspi-config nonint do_i2c 0
```

MPV provides audio decoding, playlist control, and its Unix IPC socket. SQLite is used for tag mappings and is bundled into Python, although the `sqlite3` CLI is useful for inspection and backup. Mutagen reads supported audio metadata for track ordering. `mfrc522`, `RPi.GPIO`, and `smbus-cffi` provide RFID, GPIO button/LED, and PCF8591 access.

## Uploading Music and Updating Mappings

Stop the player before changing music files or the library database:

```bash
sudo systemctl stop rfid-player.service
```

From a local computer, upload one file with `scp`:

```bash
scp "/local/path/track.flac" neonkon@PI_HOSTNAME:/home/neonkon/Music/
```

Upload an entire album directory:

```bash
scp -r "/local/path/Album Name" neonkon@PI_HOSTNAME:/home/neonkon/Music/
```

For resumable or incremental uploads, use `rsync`:

```bash
rsync -avP "/local/path/Album Name/" \
  neonkon@PI_HOSTNAME:/home/neonkon/Music/Album\ Name/
```

Replace `PI_HOSTNAME` with the Pi hostname or IP address and replace `/local/path` with the computer-side album location.

On the Pi, inspect the uploaded files and register an album:

```bash
cd ~/Offline_RFID_Music_Player
source venv/bin/activate

python3 src/multi_tag_rfid_playlist_controls.py \
  --register RFID_TAG_ID \
  /home/neonkon/Music/Album\ Name

cat "/home/neonkon/Music/Album Name/tracklist.txt"
```

`--register` calls `register_tag()` from `src/rfid_library.py`. It:

- Normalizes decimal or hexadecimal RFID serial input.
- Creates a `content` row for the album directory.
- Creates or refreshes `<album-directory>/tracklist.txt`.
- Creates or updates `tag_mappings` for the unique tag ID.
- Reuses an existing content row when the same directory is registered again.

Supported tracklist formats are MP3, FLAC, M4A, WAV, and OGG.

Clear the entire library before rebuilding a small test collection:

```bash
python3 src/multi_tag_rfid_playlist_controls.py --clear-library
```

`--clear-library` calls `clear_library()` and removes `tag_mappings`, `content_entries`, and `content` rows while preserving the SQLite schema.

Restart the player after the files and mappings are ready:

```bash
sudo systemctl start rfid-player.service
sudo systemctl status rfid-player.service
```

## Runtime and RFID Mapping

Start the player manually:

```bash
python3 src/multi_tag_rfid_playlist_controls.py
```

Register a tag to an album directory:

```bash
python3 src/multi_tag_rfid_playlist_controls.py \
  --register TAG_ID \
  /home/neonkon/Music/ALBUM_DIRECTORY
```

Decimal and colon-separated hexadecimal RFID values are accepted. Registration creates or refreshes `tracklist.txt` and supports MP3 and FLAC plus M4A, WAV, and OGG discovery.

Clear all mappings before rebuilding a small library:

```bash
python3 src/multi_tag_rfid_playlist_controls.py --clear-library
```

## Automatic Startup

Install the systemd unit after the virtual environment and hardware dependencies are ready:

```bash
sudo cp systemd/rfid-player.service /etc/systemd/system/rfid-player.service
sudo systemctl daemon-reload
sudo systemctl enable rfid-player.service
sudo systemctl start rfid-player.service
```

Check status and logs:

```bash
sudo systemctl status rfid-player.service
sudo journalctl -u rfid-player.service -f
```

## Testing

Run software regression tests from the project root:

```bash
source venv/bin/activate
python3 -m unittest discover -s tests -p 'test_*.py'
```

Hardware tests require the Raspberry Pi and connected hardware:

```bash
python3 sandbox/test_rfid_quick.py
python3 sandbox/test_buttons.py
python3 sandbox/test_potentiometer.py
python3 sandbox/test_button_led_integration.py
```

Stop the systemd player before hardware tests so two processes do not initialize the same GPIO or RFID hardware:

```bash
sudo systemctl stop rfid-player.service
```

## Potential Improvements

- Add a custom PCB or enclosure-mounted connector board.
- Add a safe shutdown switch and compatible power-management board.
- Add RFID mapping management instead of manual CLI/database operations.
- Add album art or an optional display.
- Add remote music-server support through Jellyfin or Plex.
- Add local backup/restore tooling for `data/rfid_library.db`.
- Improve recovery if MPV or the DAC becomes unavailable.
- Add per-album metadata and cover-art support beyond filenames and track numbers.

The custom PCB was intentionally avoided: snappable solderable breadboards and a GPIO breakout provide a simpler, repairable transition from breadboard testing to permanent wiring.

## Scope

This project does not support CD playback or a display. The current scope is local-audio RFID playback for MP3, FLAC, M4A, WAV, and OGG files.
