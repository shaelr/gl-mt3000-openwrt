# NeoPhoenix for the Beryl AX

> **Beryl AX (GL-MT3000)** firmware. Have a **Beryl 7 (GL-MT3600BE)**? Use [NeoPhoenix for the Beryl 7](https://github.com/misal1337/gl-mt3600be-openwrt) instead: the images are not interchangeable.

Open-source firmware for the **GL.iNet Beryl AX (GL-MT3000)** travel router: OpenWrt with a clean, familiar web interface. No GL.iNet software and no cloud services: the router contacts only what you turn on. Free, with updates from this page's releases.

![NeoPhoenix dashboard](docs/screenshots/1-dashboard.png)

<sub>Public addresses and names are blurred or removed. The web interface is the same on both routers: these pictures were taken on a Beryl 7 and adapted to the Beryl AX.</sub>

## Features

### Dashboard
- **Your ISP at a glance**: name and logo for every Internet connection, IPv4 and IPv6 addresses, uptime and the link speed of each port
- **Internet chart** for the last hour, day, week or month: throughput, latency to up to 3 services you pick, packet loss and connections, a line per ISP
- **Internet health bars**: an hourly bar per connection for the last 31 days, green, yellow or red, grey while the router was off
- **Speed test** and latency of each connection, **Wake on LAN** for wired devices (pin the ones you wake often), monthly data usage
- Router picture, NeoPhoenix, OpenWrt and Linux kernel versions, and a retro dot-matrix clock in the top bar
- **Topology** map, **Clients** with device pictures, **Ports** and **Insights**

### Internet
- **Multi-WAN failover** across the WAN port, the Wi-Fi repeater and USB tethering: order them with WAN Priority, and the dashboard follows
- **Hotel Wi-Fi repeater** with captive-portal login pages, shared with every device; saved networks join automatically
- **Internet over USB**: Android and iPhone tethering, 4G/5G modems and sticks of any maker, with their model, band, signal and USB link speed shown
- **USB Ethernet adapters** (1G to 10G: Realtek, ASIX, Aquantia and more) become extra LAN ports when plugged in
- **Gateway Ports**: switch either Ethernet port between WAN and LAN, view its link speed and chipset, and set a maximum speed
- **IPv6 Passthrough** on by default, hardware NAT (PPPoE included), Detect MTU, Smart Queues
- **Router Mode**: Access Point or DMZ
- **Zapret Unblocking**: opens sites a provider blocks by name, with no VPN and at full speed

### Wi-Fi
- **Wi-Fi 6 (AX3000: up to 2402 Mbps on 5 GHz)** with OpenWrt's MediaTek driver: DFS channels, 160 MHz, Channel AI to pick the clearest channel
- Per-network settings: fast roaming (802.11r/k/v), multicast to unicast, MAC filter, IoT mode and a one-click IoT network on 2.4 GHz
- The Wi-Fi country is set from your Internet location after a reset

### VPN and remote access
- **Tailscale** (official build): login link or auth key, exit node, subnet routes, Network Check with the nearest relays, Taildrop to a USB drive, updates from the admin console, and a login that can survive a factory reset
- **AmneziaWG**: import from the Amnezia app; shows the country, server and last handshake
- **PIA VPN**, **NordVPN** and **Proton VPN**: pick regions or import the provider's files; **Mullvad VPN** and any other WireGuard provider: import the files; **OpenVPN** for everyone else
- **WireGuard** tunnels; **Route All** and **Kill Switch** switches on every VPN, one VPN carrying all traffic at a time
- **Dynamic DNS** (Cloudflare, No-IP, Duck DNS, Porkbun and about 60 more) with **SSL certificates** from Let's Encrypt, ZeroSSL or Google, or your own; it follows the connection in use
- **WAN Access** to the web page, separately for IPv4 and IPv6

### Network and security
- **Networks**: LAN, guest and IoT networks, VLANs, and every VPN tunnel by name
- **CyberSecure**: Region Blocking by country, Parental Controls, Content Filter, encrypted DNS
- **Policy Engine**: zones, firewall policies, and routes that send chosen devices, addresses or domains through a chosen connection or VPN
- **File Sharing** from a USB drive: Samba, DLNA and WebDAV

### Management
- **One-click firmware updates** from this repository, checked every 6 hours, with optional automatic installs at a set time; or upload a file and choose what to keep
- **Search Settings**: type a setting's name (or a short one, such as DDNS or SSID); the result opens its page and marks it
- **Setup wizard** on first start; country, time zone (automatic from your connection), language and 12- or 24-hour clock
- Root password with a strength bar, SSH, scheduled restart, LED colour and night mode
- Full LuCI and a root web terminal (LAN, Tailscale and your DDNS name)

## Using the 2.5 GbE port for LAN

In builds from this fork, open **Settings → Internet → Gateway Ports**. Disconnect the upstream cable from `eth0` before selecting **LAN** so the upstream network cannot reach your LAN. Confirm the change from Wi-Fi or the other LAN port. Both ports can now serve LAN clients. Internet access requires another uplink, such as a Wi-Fi repeater or USB tethering.

The dropdown offers **WAN** on `eth0` and **WAN 2** on `eth1`, regardless of which uplink is active. Both ports use the same `br-lan` bridge in LAN mode.

In v3.0, switching either port to LAN disables its WAN connection in place, keeping the settings and ISP credentials in `/etc/config/network`. A profile saved by this fork’s v2.23 build is restored on the first switch back to WAN. In Access Point mode both ports display LAN and the dropdowns are disabled. Switching back restores the profile. If the saved settings cannot be restored, the port stays on LAN. Only the first use of `eth1` as WAN 2 creates a new DHCP connection. Ports shared by multiple interfaces may require manual configuration in LuCI.

With VLAN filtering enabled, each port remembers its own native VLAN and tagged VLAN settings. On first use, a LAN port gets the default network untagged and **Allow All** for tagged networks. **Custom** keeps only the selected networks, while **Allow All** also includes new networks. If a saved VLAN is missing or filtering was disabled, the switch back to LAN stops so you can check the bridge configuration.

## Screenshots

| | |
|:-:|:-:|
| [![Dashboard](docs/screenshots/1-dashboard.png)](docs/screenshots/1-dashboard.png)<br>**Dashboard** | [![Dashboard with a VPN carrying all traffic](docs/screenshots/2-dashboard-vpn.png)](docs/screenshots/2-dashboard-vpn.png)<br>**Dashboard with a VPN carrying all traffic** |
| [![Topology](docs/screenshots/3-topology.png)](docs/screenshots/3-topology.png)<br>**Topology** | [![Overview](docs/screenshots/4-overview.png)](docs/screenshots/4-overview.png)<br>**Overview** |
| [![Networks](docs/screenshots/5-networks.png)](docs/screenshots/5-networks.png)<br>**Networks** | [![Internet](docs/screenshots/6-internet.png)](docs/screenshots/6-internet.png)<br>**Internet** |
| [![Repeater](docs/screenshots/7-repeater.png)](docs/screenshots/7-repeater.png)<br>**Repeater** | [![VPN](docs/screenshots/8-vpn.png)](docs/screenshots/8-vpn.png)<br>**VPN** |

## Install

1. Download `berylax-neophoenix-sysupgrade.bin` from [Releases](../../releases) and check its SHA-256.
2. From GL.iNet firmware: hold **Reset** while powering on until the LED flashes blue 6 times and turns solid white, set your PC to **192.168.1.2/24**, open **http://192.168.1.1** and upload the file.
3. Open **https://192.168.8.1** and set a password.

Builds that include `patches/fork-updater.patch` check [this fork’s releases](https://github.com/shaelr/gl-mt3000-openwrt/releases) by default. The original v2.23 release still checks upstream. Use **Settings → Updates → Install from File** once to switch to a build with the new default. An explicitly configured `cortex-update.settings.repo` overrides the default. Recovery and going back to GL.iNet firmware: [docs/recovery.md](docs/recovery.md).

## How this repository works

GitHub Actions checks the [latest stable MT3600BE source release](https://github.com/misal1337/gl-mt3600be-openwrt/releases/latest) hourly. To check immediately, open [Actions → build](../../actions/workflows/build.yml), choose **Run workflow** on `main` and select **Check for a new stable MT3600BE source release**. Leave it unchecked to rebuild the current version. A scheduled check builds only when it finds a newer stable release. Missing caches and tag pushes never trigger builds.

When the hourly or manual release check finds no newer MT3600BE release, it also checks [the original MT3000 repository](https://github.com/misal1337/gl-mt3000-openwrt). New commits are merged into Git history with `git merge -s ours`, preserving every file in this fork. Review upstream MT3000 file changes separately if you want to adopt them. This merge never triggers a firmware build. If a new firmware release is due, history sync waits until a later check after publication.

The fork follows the shared release tag exactly. Untagged commits do not bump its version. For a newer release, Actions pins the tagged source commit, reads the OpenWrt default from its build script, selects the GL-MT3000 profile and applies the port and updater patches under `patches/`. It runs the port and VLAN tests, builds the firmware, checks the checksum and runs the QEMU smoke test. Only after success does it push `VERSION`, `SOURCE`, `SOURCE_COMMIT` and `OPENWRT` to `main`. The fork keeps its own workflow, documentation and patches.

After the WAN, VLAN, access point and QEMU tests pass and the update lands on main, Actions publishes the tested firmware and `SHA256SUMS` to [Releases](../../releases). The tag points to the new fork commit. Routine rebuilds do not publish. Publishing does not change the router’s automatic installation preference. Automatic installation remains opt-in.

If publication fails after main advances, use **Re-run failed jobs** on that run to resume with the same artifact. Existing public releases are never overwritten. For failures before main advances, the next hourly check retries the latest stable release. If the patch no longer applies, adapt it to the new shared source before retrying. No personal token is required.

## Credits

The web interface is based on Cortex from [g2425g-openwrt](https://github.com/dtechterminal/g2425g-openwrt) (GPL-2.0). Built on [OpenWrt](https://openwrt.org). Licensed under GPL-2.0. "Beryl" is a GL.iNet product name, used only to identify the hardware; not affiliated with GL.iNet, Tailscale, Amnezia or any ISP. Logo: [Phoenix logo concept](https://www.magnific.com/free-vector/phoenix-logo-concept_7335796.htm), designed by Freepik.
