# Konnect Local

Capture three checks from a local test page in Chrome and read the result over HTTP or MCP. Konnect Local is the small, standalone edition of the Konnect browser bridge.

![Konnect Local popup with the captured fixture checks](docs/popup.png)

## Run the demo

1. Start the bridge with Python 3.11 or newer.

   ~~~sh
   python3 bridge.py
   ~~~

2. Open Chrome Extensions, turn on Developer mode, select **Load unpacked**, and choose the **extension** directory.
3. In the Konnect Local popup, select **Open demo**. Then reopen the popup and select **Capture checks**.
4. Read the result at [the snapshot endpoint](http://127.0.0.1:8765/snapshot).

The fixture has a main heading, a primary button, and a labelled input. The extension sends only the three corresponding booleans. The bridge listens on loopback and keeps the last snapshot in memory.

## Read from MCP

Point a local stdio MCP client at the following command and call **read_demo_snapshot** after capturing the page. The bridge remains the source of the result.

~~~sh
uv run --with 'mcp>=1,<2' python mcp_server.py
~~~

## Test

~~~sh
python3 -m unittest discover -s tests
~~~

The bridge uses the Python standard library. The optional MCP reader uses the official Python SDK. See [LICENSE](LICENSE).
