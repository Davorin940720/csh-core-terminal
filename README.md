![CSH Core logo](logo.png)

# Cawood Terminal

Admin-only Home Assistant panel for opening an interactive Bash session on the Home Assistant host.

## Installation

**Home Assistant 2026.11 and later:** Go to **Settings → Marketplace → Add from link**, enter this repository URL, and install the integration. Follow the setup flow.

**Earlier Home Assistant versions:** Add this repository to HACS as a custom repository with type **Integration**, install it, restart Home Assistant, then add **Cawood Terminal** from **Settings → Devices & services → Add integration**.

The panel is restricted to Home Assistant administrators. Commands run with the privileges of the Home Assistant process. Sessions expire after 15 minutes of inactivity, with up to four sessions open at once. Install only if you want administrators to have shell access to the host.

## Support

[Report an issue](https://github.com/Davorin940720/csh-core-terminal/issues).
