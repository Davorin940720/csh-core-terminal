![CSH Core logo](logo.png)

# Cawood Terminal

Admin-only Home Assistant panel for opening an interactive Bash session on the Home Assistant host.

## Installation

1. Add this GitHub repository to HACS as a custom repository and select **Integration**.
2. Install **Cawood Terminal** from HACS.
3. Restart Home Assistant.
4. Add **Cawood Terminal** from **Settings → Devices & services → Add integration**.

The panel is restricted to Home Assistant administrators. Commands run with the privileges of the Home Assistant process. Sessions expire after 15 minutes of inactivity, with up to four sessions open at once. Install only if you want administrators to have shell access to the host.

## Support

[Report an issue](https://github.com/Davorin940720/csh-core-terminal/issues).
