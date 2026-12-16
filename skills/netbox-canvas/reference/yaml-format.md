# Canvas YAML format (netbox_canvas: 1)

```yaml
netbox_canvas: 1
canvas:
  name: Spok paging            # informational; the canvas you import into keeps its own name
  description: Paging path from senders to Spok Mobile
  footer: {show: true}         # optional: title block under the drawing
  watermark: CONFIDENTIAL      # optional: text repeated diagonally over the drawing and its exports (max 40)
  link:                        # optional: how OTHER canvases draw a link to this one
    icon: custom-vocera        # mdi-<name>, si-<slug> or custom-<slug> (uploaded custom icon); empty = link icon
    color: ff0000              # optional icon color (not for custom-… pictures)
    style: icon                # card (default) or icon (large icon with the name under it)
groups:                        # dashed boxes around related boxes
  - name: Smart Suite – Oracle
    color: f76707              # hex without "#"
    x: 980
    y: 120
    width: 640
    height: 360
nodes:                         # one entry per box; key = object type, value = its name
  - device: smsteprddb8a@psx   # name@qualifier where the name is not unique
    group: Smart Suite – Oracle
    x: 1000
    y: 180
  - service: amcomfan@smsteprddb8a
    x: 1000
    y: 340
    width: 300                 # optional size; default size if left out
    height: 100
notes:
  - text: Out-of-band backups are Spok Mobile Hosted and Soprano SMS.
    color: ffe082
    x: 0
    y: 0
    width: 300
    height: 120
connections:
  - source: {device: opc-ops01@psx}
    target: {service: amcomfan@smsteprddb8a}
    protocol: tcp              # tcp udp http https mqtt grpc smb nfs sip mgcp other
    port: 1521
    direction: uni             # uni (default) or bi
    kind: uses                 # uses (default) or proxy (target only reachable through the source)
    status: active             # active (default) planned disabled
    description: operator paging + directory
    data_description: pages
    redundancy_group: ''       # same group from one source = alternatives (primary/backup)
    hops:                      # optional: objects the connection passes through, in order
      - {device: core-sw1@psx}
    line:                      # optional look of the line on this canvas
      color: 2fb344
      shape: step              # curved straight step
      points: [[1200, 90]]     # bend points, absolute
      from: right              # side of the source box: top bottom left right top-left top-right bottom-left bottom-right
      to: left
      animate: true
      step: 1                  # number on the message path (1, 2, 3, … in order)
```

Positions (`x`, `y`) are absolute canvas coordinates, also for boxes inside a group.

## Object types and names

| Key | NetBox object | Name | Qualifier after `@` (only when the name is not unique) |
|-----|---------------|------|-------------------------------------------|
| `device` | Device | name | site slug |
| `vm` | Virtual machine | name | cluster name |
| `service` | Service | `name@host` (always) | — |
| `application` | Canvas application | name | — |
| `prefix` | Prefix | `10.1.0.0/24` | VRF name |
| `vlan` | VLAN | name | VID |
| `ip` | IP address | `10.1.0.5/24` | VRF name |
| `circuit` | Circuit | CID | provider slug |
| `canvas` | Another canvas (link box) | name | — |
| `shape` | Canvas shape | name | shape id |
| `dnsrecord` | DNS record (netbox-vitalqip) | name | `CNAME`, or `MX:target` when several of that type |
| `endpoint` | Endpoint (netbox-endpoints) | name | MAC address |
| `interface` | Interface (hop only) | `eth0@device` | — |
| `vminterface` | VM interface (hop only) | `eth0@vm` | — |
| `vrf` | VRF (hop only) | name | — |
| `tunnel` | Tunnel (hop only) | name | — |

A connection's `source`/`target` is a one-key mapping like a node (`{vm: db01}`). Give both ends a box in the same
file: the import does not check it, and an end that is not on the canvas still creates the connection in NetBox.

## Import behaviour

- Boxes, groups and notes: the file replaces the canvas layout (missing ones are removed from the canvas).
- Connections: created or updated, matched by source and target, plus protocol and port when the file gives them;
  connections not in the file stay.
- Every change is written to the NetBox changelog; with `dry_run: true` everything is rolled back and only the summary
  is returned.
