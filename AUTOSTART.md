# 🎵 Slopify Autostart Setup

This guide will help you set up Slopify Music Player to start automatically when you log into your system.

## 🚀 Quick Setup

1. **Run the setup script:**
   ```bash
   ./setup-autostart.sh
   ```

2. **That's it!** Slopify will now start automatically when you log in.

## 📁 Files Created

- `slopify-autostart.sh` - The main autostart script
- `slopify.service` - Systemd service file
- `setup-autostart.sh` - Setup script
- `~/.config/systemd/user/slopify.service` - Installed service file
- `~/.slopify-autostart.log` - Log file for debugging

## 🎮 Manual Commands

### Start/Stop the Service
```bash
# Start Slopify now
systemctl --user start slopify

# Stop Slopify
systemctl --user stop slopify

# Restart Slopify
systemctl --user restart slopify
```

### Enable/Disable Autostart
```bash
# Enable autostart (will start on login)
systemctl --user enable slopify

# Disable autostart (won't start on login)
systemctl --user disable slopify
```

### Check Status
```bash
# Check if service is running
systemctl --user status slopify

# View service logs
journalctl --user -u slopify -f

# View autostart script logs
tail -f ~/.slopify-autostart.log
```

## 🔧 Troubleshooting

### Service Won't Start
1. Check the logs:
   ```bash
   journalctl --user -u slopify -n 50
   ```

2. Check the autostart script logs:
   ```bash
   cat ~/.slopify-autostart.log
   ```

3. Verify dependencies are installed:
   ```bash
   sudo pacman -S python-pyqt6 python-pygame python-mutagen python-pillow
   ```

### Manual Testing
Test the autostart script manually:
```bash
./slopify-autostart.sh
```

### Reset Everything
To completely remove autostart:
```bash
systemctl --user stop slopify
systemctl --user disable slopify
rm ~/.config/systemd/user/slopify.service
systemctl --user daemon-reload
```

## 📝 How It Works

1. **Systemd Service**: The `slopify.service` file tells systemd to start Slopify after the graphical session loads.

2. **Autostart Script**: The `slopify-autostart.sh` script:
   - Checks for dependencies
   - Waits for the desktop to load
   - Launches Slopify
   - Logs everything for debugging

3. **Logging**: All startup attempts and errors are logged to `~/.slopify-autostart.log`.

## 🎯 Features

- ✅ **Automatic startup** on login
- ✅ **Dependency checking** before launch
- ✅ **Error logging** for debugging
- ✅ **Restart on failure** (if Slopify crashes)
- ✅ **Desktop environment detection**
- ✅ **Easy enable/disable**

## 🐛 Common Issues

### "Failed to connect to display"
- Make sure you're logged into a graphical session
- The service waits for `graphical-session.target`

### "Python dependencies not found"
- Install missing packages with pacman
- Check the log file for specific missing dependencies

### "Service won't start"
- Check if the paths in the service file are correct
- Verify the autostart script is executable
- Look at the systemd logs for errors

---

🎵 **Enjoy your automatically starting Slopify Music Player!**

