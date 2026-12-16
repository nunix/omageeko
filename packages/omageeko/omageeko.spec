# omageeko: Omarchy (quattro) for openSUSE Tumbleweed.
# Port of omarchy-pkgs/pkgbuilds/{omarchy,omarchy-settings}: upstream tree at
# the pinned commit + Tumbleweed patches (patches/) + overlay (overlay/bin
# replacements, generated stubs from overlay/stubs.tsv) + pkgmap.tsv.
# The commit lines are synced from upstream.lock by layers/03-omarchy-core/install.sh.
%global commit 1b37ae97a9c2f52ed8ad156182f6b6505175d10e
%global commit_date 20261204
%global upstream_release 4.6.0
%global shortcommit %(echo %{commit} | cut -c1-7)
# RPM forbids '-' in Version; '~' keeps a pre-release (4.5.0-rc2) sorting before its final release
%global rpm_release %(echo %{upstream_release} | tr - '~')

Name:           omageeko
Version:        %{rpm_release}+git%{commit_date}.%{shortcommit}
Release:        1.omageeko%{?dist}
Summary:        Omarchy desktop (quattro) on openSUSE Tumbleweed
License:        MIT
URL:            https://github.com/omacom/omarchy
Source0:        %{url}/archive/%{commit}.tar.gz#/omarchy-%{commit}.tar.gz
# Omarchy 4.6 split theme media out of the omarchy tarball into these packages
# (omarchy-pkgs/pkgbuilds/omarchy-themes-{backgrounds,intros,loops}); %install
# replaces themes/*/backgrounds with them, so intros and live loops work on
# the pinned tree already. Checksums are pinned in the PKGBUILDs upstream.
%global themes_backgrounds_ver 2026.12.01
%global themes_intros_ver      2026.12.03
%global themes_loops_ver       2026.11.30
Source1:        https://github.com/omacom/omarchy-themes-backgrounds/archive/refs/tags/v%{themes_backgrounds_ver}.tar.gz#/omarchy-themes-backgrounds-%{themes_backgrounds_ver}.tar.gz
Source2:        https://github.com/omacom/omarchy-themes-intros/archive/refs/tags/v%{themes_intros_ver}.tar.gz#/omarchy-themes-intros-%{themes_intros_ver}.tar.gz
Source3:        https://github.com/omacom/omarchy-themes-loops/archive/refs/tags/v%{themes_loops_ver}.tar.gz#/omarchy-themes-loops-%{themes_loops_ver}.tar.gz
BuildArch:      noarch
BuildRequires:  ImageMagick
BuildRequires:  sudo
BuildRequires:  patch
BuildRequires:  python3
# make-icon-font.py: the omageeko bar/menu icon font
BuildRequires:  python3dist(fonttools)
# %install re-encodes Level 6.0 intros/loops to 5.1 (libopenh264's limit);
# the builder's ffmpeg must have the native decoder (Packman, see layer 00
# builder Containerfile)
BuildRequires:  ffmpeg
Requires:       %{name}-settings = %{version}-%{release}
Requires:       hyprland
Requires:       quickshell
Requires:       uwsm
Requires:       xdg-desktop-portal-hyprland
Requires:       wireplumber
Requires:       pipewire
Requires:       gnome-keyring
Requires:       gum
# Omarchy installs its default CLI tools and runtimes with mise (mise.jdx.dev RPM repo, added by layer 03)
Requires:       mise
Requires:       jq
Requires:       git-core
Requires:       perl
Requires:       fakeroot
Requires:       snapper
Requires:       jetbrains-mono-nerd-fonts
# Implicit on Arch: omarchy-provision-user and notifications call these
Requires:       xdg-user-dirs
Requires:       libnotify-tools
# omarchy-pkg-add installs Flathub apps where Tumbleweed has no package (omageeko's AUR stand-in)
Requires:       flatpak
# omageeko-box: apps from Omarchy's Arch repo in a distrobox
Requires:       distrobox
Requires:       podman
# Scripts are run by Omarchy's own launchers; don't derive interpreter/module deps
%global __requires_exclude_from ^%{_datadir}/omarchy/.*$

%description
The Omarchy desktop from omacom/omarchy (branch quattro) packaged for openSUSE
Tumbleweed: omarchy-* commands, the Quickshell desktop shell, themes,
migrations and install scripts under /usr/share/omarchy. Arch-specific
commands are ported to zypper/snapper/sdbootutil or stubbed with a reason.

%package        settings
Summary:        Omarchy user defaults, /etc/skel content, fonts and system defaults
Requires:       bash
Requires:       curl
Requires:       gum
Requires:       hicolor-icon-theme

%description    settings
Static defaults shipped before user creation: /etc/skel (configs, launchers,
state markers), the resync copy under /usr/share/omarchy, application defaults
in /etc, sudoers rules for Omarchy helpers, fonts, icons and systemd user units.
Tumbleweed-sensitive upstream files (os-release, nsswitch.conf, limine,
mkinitcpio, sddm) are deliberately not shipped.

%package        session
Summary:        Omarchy Hyprland session managed by uwsm
Requires:       %{name} = %{version}-%{release}
Requires:       uwsm
Requires:       hyprland
# omageeko-session-restore: Python, its login notification and the default browser lookup
Requires:       /usr/bin/python3
Requires:       libnotify-tools
Requires:       xdg-utils

%description    session
The "Omarchy (Hyprland uwsm)" Wayland session for display managers, the uwsm
environment file that sets OMARCHY_PATH/PATH/TERMINAL/EDITOR for the session,
the systemd drop-in that keeps the shell alive across compositor exits, and
session restore: the apps open at a reboot reopen on their workspaces
(omageeko-session-restore, its autosave timer and login offer).

%package        hardware
Summary:        omageeko hardware integration for Tumbleweed laptops
Requires:       wireplumber
Requires:       socat
Requires:       jq
# btmgmt for the Bluetooth LE Device Privacy Mode helper
Requires:       bluez

%description    hardware
Hardware defaults omageeko adds on top of Omarchy: readable names for laptop
codec devices exposed through ALSA UCM (headphone jack, headset mic, speakers,
internal microphone) so Omarchy's audio panel can tell them apart, and a watcher
that re-wakes monitors listed in ~/.config/omageeko/monitor-wake-kick when they
reconnect after deep standby but stay dark, and a service that puts bonded
Bluetooth LE devices into Device Privacy Mode so they can reconnect.

%package        system
Summary:        Omarchy memory and scheduling defaults for Tumbleweed
Requires:       zram-generator
# systemd-oomd ships in Tumbleweed's systemd-experimental
Requires:       systemd-experimental
Requires:       scx
Requires:       procps
Requires:       udev

%description    system
Omarchy's memory and scheduling stack adapted to the stock Tumbleweed kernel:
swap on zram (zstd) with zswap off, reclaim and writeback sysctls tuned for
zram, BBR with fq, raised inotify limits, systemd-oomd killing only user apps
under sustained memory pressure, and the Kyber I/O scheduler on whole disks,
all from Omarchy's own files. omageeko adds the multi-gen LRU (built into
Omarchy's kernel) and sched_ext's scx_lavd in place of Omarchy's BORE kernel
patch. Layer 08 enables the services.

%prep
%setup -q -n omarchy-%{commit}
# Theme media split packages (Source1-3), unpacked for %install
mkdir -p theme-media/backgrounds theme-media/intros theme-media/loops
tar xzf %{SOURCE1} -C theme-media/backgrounds --strip-components=1
tar xzf %{SOURCE2} -C theme-media/intros --strip-components=1
tar xzf %{SOURCE3} -C theme-media/loops --strip-components=1
for p in %{_sourcedir}/patches/*.patch; do
  patch -p1 --fuzz=0 --no-backup-if-mismatch -i "$p"
done
# Menu: Tumbleweed labels/icons and dropped entries (fails on upstream drift)
python3 %{_sourcedir}/menu-transform.py
# Overlay: full replacements of Arch-coupled commands
cp -f %{_sourcedir}/overlay/bin/* bin/
# Overlay: additions to the Quickshell desktop tree (e.g. agent icons)
[[ ! -d %{_sourcedir}/overlay/shell ]] || cp -a %{_sourcedir}/overlay/shell/. shell/
# Stubs: keep upstream's omarchy: metadata so the CLI router still lists them
while IFS=$'\t' read -r cmd where reason; do
  [[ -z $cmd || $cmd == \#* ]] && continue
  [[ -f bin/$cmd ]] || { echo "stub target bin/$cmd not in upstream" >&2; exit 1; }
  if [[ $where == "n/a" ]]; then
    msg="not applicable on Tumbleweed: $reason"
  else
    msg="not ported yet (omageeko $where): $reason"
  fi
  {
    echo '#!/bin/bash'
    echo
    grep -E '^# omarchy:' "bin/$cmd" || true
    echo "# omageeko: stub, $msg"
    echo
    printf 'echo %q >&2\n' "omageeko: $cmd is $msg"
    echo 'exit 1'
  } > "bin/$cmd.new"
  mv "bin/$cmd.new" "bin/$cmd"
done < %{_sourcedir}/overlay/stubs.tsv

%build
# One-glyph icon font (U+E900, Omarchy's code point and metrics): the bar menu
# button and Update › Omageeko draw it instead of Omarchy's logo
python3 %{_sourcedir}/make-icon-font.py %{_sourcedir}/overlay/share/branding/omageeko-icon.txt omageeko.ttf omageeko.pbm
# The same mark as the "omarchy" app icon (icon.png, pixmaps, hicolor): openSUSE green on transparent
magick omageeko.pbm -colorspace sRGB -type TrueColorAlpha -sample 300x300\! -fill '#73ba25' -opaque black -transparent white PNG32:icon.png

%install
# ---- omageeko (core): mirrors pkgbuilds/omarchy
install -d %{buildroot}%{_bindir} %{buildroot}%{_datadir}/omarchy/bin
for bin in bin/*; do
  [[ -f $bin ]] || continue
  base=$(basename "$bin")
  case "$base" in
    omarchy-debug|omarchy-debug-idle|omarchy-upload-log) continue ;;
  esac
  install -m755 "$bin" %{buildroot}%{_bindir}/$base
  ln -s %{_bindir}/$base %{buildroot}%{_datadir}/omarchy/bin/$base
done
cp -a install themes migrations shell %{buildroot}%{_datadir}/omarchy/
# Replace each theme's media with the 4.6 split packages wholesale: upstream
# renamed some stills/intros (e.g. Nord), so copying over the pinned tree's
# backgrounds would duplicate them and break intro stem matching.
apply_theme_media() {
  theme=$1
  [[ -d theme-media/backgrounds/$theme ]] || return 0
  rm -rf "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds"
  install -d "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds"
  cp -a "theme-media/backgrounds/$theme/." "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds/"
  for media in intros loops; do
    [[ -d theme-media/$media/$theme ]] || continue
    install -d "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds/$media"
    for f in theme-media/$media/$theme/*.mp4; do
      [[ -f $f ]] || continue
      install -m644 "$f" "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds/$media/"
    done
    # Re-encode streams libopenh264 cannot decode to 5.1 within its limits:
    # Level 6.0, or a frame over Level 5.1's 36456 macroblocks (some streams
    # signal 5.1 yet exceed it). TW ffmpeg/mpv's only H.264 decoder is
    # libopenh264 ("intro decode failed" in owe); the builder's Packman
    # ffmpeg has the native decoder to re-encode with.
    for f in "%{buildroot}%{_datadir}/omarchy/themes/$theme/backgrounds/$media/"*.mp4; do
      [[ -f $f ]] || continue
      level=$(ffprobe -v error -select_streams v:0 -show_entries stream=level -of csv=p=0 "$f" 2>/dev/null || true)
      w=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$f" 2>/dev/null || true)
      h=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$f" 2>/dev/null || true)
      mbs=0
      [[ $w =~ ^[0-9]+$ && $h =~ ^[0-9]+$ ]] && mbs=$(( (w + 15) / 16 * ((h + 15) / 16) ))
      if [[ $level =~ ^[0-9]+$ ]] && (( level > 51 || mbs > 36456 )); then
        ffmpeg -y -v error -i "$f" -vf "scale=3840:2160:force_original_aspect_ratio=decrease:force_divisible_by=2" -c:v libx264 -profile:v high -level 5.1 -pix_fmt yuv420p -preset medium -crf 17 -an "${f%.mp4}.tmp.mp4" </dev/null && mv -f "${f%.mp4}.tmp.mp4" "$f"
      fi
    done
  done
}
for theme_dir in themes/*/; do
  apply_theme_media "$(basename "$theme_dir")"
done
# Anduril BlueChip only exists upstream >= 4.6: its theme files ship in the
# overlay (overlay/share/themes/anduril-bluechip) and get the same media here.
if [[ ! -d themes/anduril-bluechip && -d %{_sourcedir}/overlay/share/themes/anduril-bluechip ]]; then
  install -d "%{buildroot}%{_datadir}/omarchy/themes/anduril-bluechip"
  cp -a %{_sourcedir}/overlay/share/themes/anduril-bluechip/. "%{buildroot}%{_datadir}/omarchy/themes/anduril-bluechip/"
  apply_theme_media anduril-bluechip
fi
install -m644 version %{buildroot}%{_datadir}/omarchy/version
install -d %{buildroot}%{_sysconfdir}/skel/.local/state/omarchy/migrations
for migration in migrations/*.sh; do
  touch %{buildroot}%{_sysconfdir}/skel/.local/state/omarchy/migrations/$(basename "$migration")
done
# omageeko helpers and data
install -Dm644 %{_sourcedir}/overlay/share/lib/pkg.sh %{buildroot}%{_datadir}/omageeko/lib/pkg.sh
install -Dm644 %{_sourcedir}/pkgmap.tsv %{buildroot}%{_datadir}/omageeko/pkgmap.tsv
install -Dm644 %{_sourcedir}/overlay/stubs.tsv %{buildroot}%{_datadir}/omageeko/stubs.tsv
install -Dm644 %{_sourcedir}/overlay/share/repos.tsv %{buildroot}%{_datadir}/omageeko/repos.tsv
install -Dm755 %{_sourcedir}/omageeko-bump %{buildroot}%{_datadir}/omageeko/tools/omageeko-bump
install -Dm644 %{_sourcedir}/migrations.tsv %{buildroot}%{_datadir}/omageeko/migrations.tsv
mkdir -p %{buildroot}%{_datadir}/omageeko/agents/skills
cp -a %{_sourcedir}/overlay/share/agents/skills/omageeko %{buildroot}%{_datadir}/omageeko/agents/skills/
echo "%{commit}" > %{buildroot}%{_datadir}/omageeko/upstream-commit

# ---- omageeko-settings: mirrors pkgbuilds/omarchy-settings (Tumbleweed subset)
install -d %{buildroot}%{_sysconfdir}/skel/.config %{buildroot}%{_datadir}/omarchy/config
cp -a config/. %{buildroot}%{_sysconfdir}/skel/.config/
cp -a config/. %{buildroot}%{_datadir}/omarchy/config/
install -Dm644 default/bashrc %{buildroot}%{_sysconfdir}/skel/.bashrc

# /etc defaults safe on Tumbleweed (the rest belongs to later layers or doesn't apply)
for path in fastfetch/config.jsonc xdg/kitty/kitty.conf xkb/rules/evdev xkb/symbols/omarchy \
            gnupg/dirmngr.conf profile.d/omarchy.sh tmpfiles.d/omarchy-nopasswd-sudo.conf \
            sysctl.d/90-omarchy-arp.conf; do
  install -Dm644 etc/$path %{buildroot}%{_sysconfdir}/$path
done
for f in etc/mise/conf.d/*; do
  install -Dm644 "$f" %{buildroot}%{_sysconfdir}/mise/conf.d/$(basename "$f")
done
install -d -m750 %{buildroot}%{_sysconfdir}/sudoers.d
for f in etc/sudoers.d/*; do
  install -m440 "$f" %{buildroot}%{_sysconfdir}/sudoers.d/$(basename "$f")
done

install -Dm644 default/fontconfig/conf.avail/50-omarchy.conf %{buildroot}%{_datadir}/fontconfig/conf.avail/50-omarchy.conf
install -d %{buildroot}%{_sysconfdir}/fonts/conf.d
ln -sfn %{_datadir}/fontconfig/conf.avail/50-omarchy.conf %{buildroot}%{_sysconfdir}/fonts/conf.d/50-omarchy.conf
install -Dm644 default/xdg-terminal-exec/hyprland-xdg-terminals.list %{buildroot}%{_datadir}/xdg-terminal-exec/hyprland-xdg-terminals.list
install -Dm644 default/applications/mimeapps.list %{buildroot}%{_datadir}/applications/mimeapps.list
# Hidden chromium.desktop alias for TW's chromium-browser.desktop
install -Dm644 %{_sourcedir}/overlay/share/applications/chromium.desktop %{buildroot}%{_datadir}/applications/chromium.desktop

install -d %{buildroot}%{_userunitdir}
for unit in default/systemd/user/*.service; do
  install -m644 "$unit" %{buildroot}%{_userunitdir}/$(basename "$unit")
done
# User slice/drop-ins upstream's settings package puts in /etc/systemd/user
# (the *.service glob above misses them; migrations 1795538865/1795600968
# gate on the session slice and app-models slice landing)
install -Dm644 etc/systemd/user/session.slice.d/10-omarchy.conf \
  %{buildroot}%{_userunitdir}/session.slice.d/10-omarchy.conf
install -Dm644 etc/systemd/user/app-models.slice \
  %{buildroot}%{_userunitdir}/app-models.slice
install -Dm644 etc/systemd/user/omarchy-agent-local-model-.service.d/10-omarchy.conf \
  %{buildroot}%{_userunitdir}/omarchy-agent-local-model-.service.d/10-omarchy.conf
ln -sfn omarchy-migrate-notify.service %{buildroot}%{_userunitdir}/omarchy-update-user-notify.service

install -d %{buildroot}%{_datadir}/omarchy/applications %{buildroot}%{_sysconfdir}/skel/.local/share/applications
cp -a applications/. %{buildroot}%{_datadir}/omarchy/applications/
rm -rf %{buildroot}%{_datadir}/omarchy/applications/icons
cp applications/*.desktop %{buildroot}%{_sysconfdir}/skel/.local/share/applications/
if compgen -G 'applications/hidden/*.desktop' >/dev/null; then
  cp applications/hidden/*.desktop %{buildroot}%{_sysconfdir}/skel/.local/share/applications/
fi
for icon in applications/icons/*; do
  [[ -f $icon ]] || continue
  icon_name=$(basename "$icon")
  icon_id=$(printf '%%s\n' "${icon_name%%.*}" | tr '[:upper:]' '[:lower:]' | sed 's/[^[:alnum:]]\+/-/g; s/^-//; s/-$//')
  case "$icon_name" in
    *.svg) install -Dm644 "$icon" %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/$icon_id.svg ;;
    *)
      install -d %{buildroot}%{_datadir}/icons/hicolor/{256x256,48x48}/apps
      magick "$icon" -thumbnail 256x256 -background transparent -gravity center -extent 256x256 \
        "PNG32:%{buildroot}%{_datadir}/icons/hicolor/256x256/apps/$icon_id.png"
      magick "$icon" -thumbnail 48x48 -background transparent -gravity center -extent 48x48 \
        "PNG32:%{buildroot}%{_datadir}/icons/hicolor/48x48/apps/$icon_id.png"
      ;;
  esac
done

install -d %{buildroot}%{_datadir}/omarchy/default
cp -a default/. %{buildroot}%{_datadir}/omarchy/default/
install -Dm644 default/fonts/omarchy/omarchy.ttf %{buildroot}%{_datadir}/fonts/omarchy/omarchy.ttf
install -Dm644 omageeko.ttf %{buildroot}%{_datadir}/fonts/omageeko/omageeko.ttf

# omageeko wordmark (same block font as Omarchy's) replaces the Omarchy logo
install -Dm644 %{_sourcedir}/overlay/share/branding/logo.txt %{buildroot}%{_datadir}/omarchy/logo.txt
install -Dm644 logo.svg %{buildroot}%{_datadir}/omarchy/logo.svg
install -Dm644 icon.txt %{buildroot}%{_datadir}/omarchy/icon.txt
install -Dm644 icon.png %{buildroot}%{_datadir}/omarchy/icon.png
install -Dm644 icon.png %{buildroot}%{_datadir}/pixmaps/omarchy.png
install -Dm644 icon.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/omarchy.png
install -Dm644 %{_sourcedir}/overlay/share/branding/logo.txt %{buildroot}%{_sysconfdir}/skel/.config/omarchy/branding/screensaver.txt
install -Dm644 logo.txt %{buildroot}%{_datadir}/omageeko/omarchy-logo.txt
# fastfetch/About logo: the omageeko mark (Omarchy's logo with a G inside, as on the bar); the original is kept for comparison
install -Dm644 %{_sourcedir}/overlay/share/branding/omageeko-icon.txt %{buildroot}%{_sysconfdir}/skel/.config/omarchy/branding/about.txt
install -Dm644 icon.txt %{buildroot}%{_datadir}/omageeko/omarchy-about.txt
install -Dm644 default/hypr/toggles/flags.lua %{buildroot}%{_sysconfdir}/skel/.local/state/omarchy/toggles/hypr/flags.lua
install -Dm644 default/nautilus-python/extensions/localsend.py %{buildroot}%{_sysconfdir}/skel/.local/share/nautilus-python/extensions/localsend.py
install -Dm644 default/nautilus-python/extensions/transcode.py %{buildroot}%{_sysconfdir}/skel/.local/share/nautilus-python/extensions/transcode.py
install -Dm644 default/tensaku/state.toml %{buildroot}%{_sysconfdir}/skel/.local/state/tensaku/state.toml

install -m755 bin/omarchy-upload-log bin/omarchy-debug bin/omarchy-debug-idle %{buildroot}%{_bindir}/

# ---- omageeko-session (layer 04)
# Upstream installs the session to /usr/local/share for sddm; lightdm reads /usr/share
install -Dm644 default/wayland-sessions/omarchy.desktop %{buildroot}%{_datadir}/wayland-sessions/omarchy.desktop
install -Dm644 default/uwsm/env.d/10-omarchy %{buildroot}%{_datadir}/uwsm/env.d/10-omarchy
install -Dm644 %{_sourcedir}/overlay/share/uwsm/20-omageeko-flatpak %{buildroot}%{_datadir}/uwsm/env.d/20-omageeko-flatpak
install -Dm644 etc/systemd/user/wayland-wm@hyprland.desktop.service.d/10-keep-shell.conf \
  %{buildroot}%{_sysconfdir}/systemd/user/wayland-wm@hyprland.desktop.service.d/10-keep-shell.conf
# Session restore (docs/session-restore.md); omageeko-session-restore itself comes from overlay/bin
for unit in omageeko-session-restore-offer.service omageeko-session-restore-save.service omageeko-session-restore-save.timer; do
  install -Dm644 %{_sourcedir}/overlay/share/systemd/$unit %{buildroot}%{_userunitdir}/$unit
done

# ---- omageeko-hardware (layer 05)
install -Dm644 %{_sourcedir}/overlay/share/wireplumber/60-omageeko-ucm-labels.conf \
  %{buildroot}%{_datadir}/wireplumber/wireplumber.conf.d/60-omageeko-ucm-labels.conf
install -Dm644 %{_sourcedir}/overlay/share/udev/60-omageeko-ddcutil-i2c.rules %{buildroot}%{_udevrulesdir}/60-omageeko-ddcutil-i2c.rules
install -Dm644 %{_sourcedir}/overlay/share/systemd/omageeko-monitor-wake-kick.service \
  %{buildroot}%{_userunitdir}/omageeko-monitor-wake-kick.service
install -Dm755 %{_sourcedir}/overlay/share/libexec/bt-device-privacy %{buildroot}%{_libexecdir}/omageeko/bt-device-privacy
install -Dm644 %{_sourcedir}/overlay/share/systemd/omageeko-bt-device-privacy.service %{buildroot}%{_unitdir}/omageeko-bt-device-privacy.service
install -Dm644 %{_sourcedir}/overlay/share/systemd/omageeko-bt-device-privacy.timer %{buildroot}%{_unitdir}/omageeko-bt-device-privacy.timer
# bluetooth.service is normally pulled in only by udev when hci0 appears. A
# soft-reboot (rebootmgr after transactional-update) keeps the kernel and the
# device, so no add event and no bluetoothd. Want it from multi-user too; the
# unit's ConditionPathIsDirectory=/sys/class/bluetooth keeps adapterless hosts quiet.
install -d %{buildroot}%{_unitdir}/multi-user.target.wants
ln -s ../bluetooth.service %{buildroot}%{_unitdir}/multi-user.target.wants/bluetooth.service

# ---- omageeko-system (layer 08): Omarchy's files, at Tumbleweed's vendor paths
install -Dm644 default/systemd/zram-generator.conf.d/90-omarchy.conf \
  %{buildroot}%{_prefix}/lib/systemd/zram-generator.conf.d/90-omarchy.conf
for f in 99-omarchy-sysctl.conf 90-omarchy-file-watchers.conf 99-omarchy-desktop.conf 99-omarchy-nmi-watchdog.conf; do
  install -Dm644 etc/sysctl.d/$f %{buildroot}%{_sysctldir}/$f
done
install -Dm644 etc/systemd/oomd.conf.d/10-omarchy.conf %{buildroot}%{_prefix}/lib/systemd/oomd.conf.d/10-omarchy.conf
install -Dm644 etc/systemd/journald.conf.d/10-omarchy.conf %{buildroot}%{_prefix}/lib/systemd/journald.conf.d/10-omarchy.conf
install -Dm644 etc/systemd/logind.conf.d/30-lid-external-power.conf %{buildroot}%{_prefix}/lib/systemd/logind.conf.d/30-lid-external-power.conf
install -Dm644 default/systemd/user/app.slice.d/10-oomd.conf %{buildroot}%{_userunitdir}/app.slice.d/10-oomd.conf
install -Dm644 etc/tmpfiles.d/omarchy-zswap.conf %{buildroot}%{_tmpfilesdir}/omarchy-zswap.conf
install -Dm644 etc/tmpfiles.d/omarchy-intel-hwp-boost.conf %{buildroot}%{_tmpfilesdir}/omarchy-intel-hwp-boost.conf
install -Dm644 etc/tmpfiles.d/omarchy-power-profiles.conf %{buildroot}%{_tmpfilesdir}/omarchy-power-profiles.conf
install -Dm644 etc/tmpfiles.d/omarchy-thp.conf %{buildroot}%{_tmpfilesdir}/omarchy-thp.conf
install -Dm644 etc/udev/rules.d/60-omarchy-io-scheduler.rules %{buildroot}%{_udevrulesdir}/60-omarchy-io-scheduler.rules
install -Dm644 etc/udev/rules.d/60-omarchy-nvme-tuning.rules %{buildroot}%{_udevrulesdir}/60-omarchy-nvme-tuning.rules
install -Dm644 %{_sourcedir}/overlay/share/system/omageeko-mglru.conf %{buildroot}%{_tmpfilesdir}/omageeko-mglru.conf
install -Dm644 %{_sourcedir}/overlay/share/system/scx-lavd.conf %{buildroot}%{_unitdir}/scx.service.d/10-omageeko-lavd.conf

%check
# Every sudoers rule must parse
for f in %{buildroot}%{_sysconfdir}/sudoers.d/*; do
  visudo -cqf "$f"
done
# Stubs and overlay must not leave pacman calls in the commands we touched
# (code lines only: upstream's # omarchy:summary= text still says "pacman")
for f in $(cut -f1 %{_sourcedir}/overlay/stubs.tsv | grep -v '^#') $(ls %{_sourcedir}/overlay/bin); do
  # Commands that run pacman inside the Arch distrobox opt out explicitly
  grep -q '^# omageeko: pacman-inside-box' %{buildroot}%{_bindir}/$f && continue
  if grep -vE '^[[:space:]]*#' %{buildroot}%{_bindir}/$f | grep -qE '(^|[[:space:];&|(`])(pacman|yay|expac|paccache|checkupdates)([[:space:]]|$)'; then
    echo "pacman left in $f" >&2
    exit 1
  fi
done

%files
%license LICENSE
%{_bindir}/omarchy*
%{_bindir}/omageeko-box
%{_bindir}/omageeko-update
%{_bindir}/omageeko-link-skills
%exclude %{_bindir}/omarchy-upload-log
%exclude %{_bindir}/omarchy-debug
%exclude %{_bindir}/omarchy-debug-idle
%dir %{_datadir}/omarchy
%{_datadir}/omarchy/bin/
%{_datadir}/omarchy/install/
%{_datadir}/omarchy/themes/
%{_datadir}/omarchy/migrations/
%{_datadir}/omarchy/shell/
%{_datadir}/omarchy/version
%{_datadir}/omageeko/
%dir %{_sysconfdir}/skel/.local
%dir %{_sysconfdir}/skel/.local/state
%dir %{_sysconfdir}/skel/.local/state/omarchy
%{_sysconfdir}/skel/.local/state/omarchy/migrations/

%files settings
%{_bindir}/omarchy-upload-log
%{_bindir}/omarchy-debug
%{_bindir}/omarchy-debug-idle
%{_datadir}/omarchy/config/
%{_datadir}/omarchy/applications/
%{_datadir}/omarchy/default/
%{_datadir}/omarchy/logo.*
%{_datadir}/omarchy/icon.*
%config(noreplace) %{_sysconfdir}/skel/.bashrc
%{_sysconfdir}/skel/.config/
%{_sysconfdir}/skel/.local/share/
%{_sysconfdir}/skel/.local/state/omarchy/toggles/
%{_sysconfdir}/skel/.local/state/tensaku/
%config(noreplace) %{_sysconfdir}/fastfetch/
%config(noreplace) %{_sysconfdir}/xdg/kitty/
%config %{_sysconfdir}/xkb/
%config(noreplace) %{_sysconfdir}/gnupg/dirmngr.conf
%dir %{_sysconfdir}/gnupg
%config %{_sysconfdir}/profile.d/omarchy.sh
%config %{_sysconfdir}/tmpfiles.d/omarchy-nopasswd-sudo.conf
%config(noreplace) %{_sysconfdir}/sysctl.d/90-omarchy-arp.conf
%config(noreplace) %{_sysconfdir}/mise/
%config %attr(0440,root,root) %{_sysconfdir}/sudoers.d/omarchy-*
%{_datadir}/fontconfig/conf.avail/50-omarchy.conf
%config %{_sysconfdir}/fonts/conf.d/50-omarchy.conf
%dir %{_datadir}/xdg-terminal-exec
%{_datadir}/xdg-terminal-exec/hyprland-xdg-terminals.list
%{_datadir}/applications/mimeapps.list
%{_datadir}/applications/chromium.desktop
%{_userunitdir}/*.service
%{_userunitdir}/app-models.slice
%dir %{_userunitdir}/session.slice.d
%{_userunitdir}/session.slice.d/10-omarchy.conf
%dir %{_userunitdir}/omarchy-agent-local-model-.service.d
%{_userunitdir}/omarchy-agent-local-model-.service.d/10-omarchy.conf
%exclude %{_userunitdir}/omageeko-session-restore-*
%{_datadir}/fonts/omarchy/
%{_datadir}/fonts/omageeko/
%{_datadir}/pixmaps/omarchy.png
%{_datadir}/icons/hicolor/*/apps/*

%files session
%{_datadir}/wayland-sessions/omarchy.desktop
%dir %{_datadir}/uwsm/env.d
%{_datadir}/uwsm/env.d/10-omarchy
%{_datadir}/uwsm/env.d/20-omageeko-flatpak
%dir %{_sysconfdir}/systemd/user/wayland-wm@hyprland.desktop.service.d
%config %{_sysconfdir}/systemd/user/wayland-wm@hyprland.desktop.service.d/10-keep-shell.conf
%{_bindir}/omageeko-session-restore
%{_userunitdir}/omageeko-session-restore-offer.service
%{_userunitdir}/omageeko-session-restore-save.service
%{_userunitdir}/omageeko-session-restore-save.timer

%post system
# Apply now instead of at the next boot. zram0 and the services are started by
# layer 08 (enabling units is a layer decision, not a package side effect).
%{_sbindir}/sysctl --system >/dev/null 2>&1 || :
systemd-tmpfiles --create --boot omarchy-zswap.conf omageeko-mglru.conf omarchy-intel-hwp-boost.conf omarchy-power-profiles.conf omarchy-thp.conf >/dev/null 2>&1 || :
udevadm control --reload >/dev/null 2>&1 || :
udevadm trigger --subsystem-match=block --action=change >/dev/null 2>&1 || :
systemctl daemon-reload >/dev/null 2>&1 || :
systemctl try-restart systemd-oomd.service scx.service >/dev/null 2>&1 || :

%files system
%dir %{_prefix}/lib/systemd/zram-generator.conf.d
%{_prefix}/lib/systemd/zram-generator.conf.d/90-omarchy.conf
%{_sysctldir}/99-omarchy-sysctl.conf
%{_sysctldir}/90-omarchy-file-watchers.conf
%{_sysctldir}/99-omarchy-desktop.conf
%{_sysctldir}/99-omarchy-nmi-watchdog.conf
%dir %{_prefix}/lib/systemd/oomd.conf.d
%{_prefix}/lib/systemd/oomd.conf.d/10-omarchy.conf
%dir %{_prefix}/lib/systemd/journald.conf.d
%{_prefix}/lib/systemd/journald.conf.d/10-omarchy.conf
%dir %{_prefix}/lib/systemd/logind.conf.d
%{_prefix}/lib/systemd/logind.conf.d/30-lid-external-power.conf
%dir %{_userunitdir}/app.slice.d
%{_userunitdir}/app.slice.d/10-oomd.conf
%{_tmpfilesdir}/omarchy-zswap.conf
%{_tmpfilesdir}/omageeko-mglru.conf
%{_tmpfilesdir}/omarchy-intel-hwp-boost.conf
%{_tmpfilesdir}/omarchy-power-profiles.conf
%{_tmpfilesdir}/omarchy-thp.conf
%{_udevrulesdir}/60-omarchy-io-scheduler.rules
%{_udevrulesdir}/60-omarchy-nvme-tuning.rules
%dir %{_unitdir}/scx.service.d
%{_unitdir}/scx.service.d/10-omageeko-lavd.conf

%post hardware
# ddcutil i2c rule: apply to the existing devices without a reboot
udevadm control --reload >/dev/null 2>&1 || :
udevadm trigger --subsystem-match=i2c-dev --action=change >/dev/null 2>&1 || :

%files hardware
%{_datadir}/wireplumber/wireplumber.conf.d/60-omageeko-ucm-labels.conf
%{_udevrulesdir}/60-omageeko-ddcutil-i2c.rules
%{_bindir}/omageeko-monitor-wake-kick
%{_userunitdir}/omageeko-monitor-wake-kick.service
%dir %{_libexecdir}/omageeko
%{_libexecdir}/omageeko/bt-device-privacy
%{_unitdir}/omageeko-bt-device-privacy.service
%{_unitdir}/omageeko-bt-device-privacy.timer
%{_unitdir}/multi-user.target.wants/bluetooth.service
