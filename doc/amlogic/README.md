# Amlogic A113D controlboard V1.1

[SolidCraft revision 4](amlogic-v1.1-rev4.sc) · [STEP assembly](amlogic-v1.1-rev4.step) · [Revision 2 front](amlogic-v1.1-rev2.png) · [Revision 2 underside](amlogic-v1.1-rev2-bottom.png) · [CadQuery source](build.py)

Use this model to check Ampminer mounting and clearances. The supplied [DXF](../amlogic%20drawing.dxf) and [STEP](../amlogic-model.step) remain the references for the outline and mounting pattern. The export preserves the input STEP coordinate frame. The script uses millimetres from the left, front and top PCB planes with USB on the left and Ethernet facing the viewer. This datum in the STEP is approximately (−55.096555, −48.926787, −5.831562) mm. Positive Y points toward the fan connectors.

## Ampminer stack

### USB jumper and WiFi adapter

[SolidCraft assembly](ampminer-stack-usb.sc) · [Stack preview](ampminer-stack-usb.png) · [Plug detail](ampminer-usb-detail.png) · [Cable STEP](../../3d/USB-C-to-Micro-B.step) · [Cable preview](usb-jumper.png)

The jumper connects Amlogic J6 (Micro-B) to Ampminer J1 (USB-C). At the saved 15 mm standoff height, the loop extends **29.32 mm past the front edge of the Amlogic PCB**. SolidCraft found no interference between the cable and the assembly, including the WiFi adapter. All 19 joints solve. The ten existing imported-body repair warnings remain.

The model assumes a 2.6 mm jacket and 35 mm of flexible cable between the molded strain reliefs, about 75 mm tip to tip along the centerline. The tightest modeled bend radius is 8.84 mm at the saved height. Check the actual cable's bend limit and plug dimensions before sizing an enclosure. The plug shapes use the [Micro-B](https://usb.org/sites/default/files/CabConn20.pdf#page=41) and [USB-C](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019_0.pdf#page=58) drawings as references, with simplified contacts and shells fitted to the modeled sockets.

Each plug is attached to its own board. The **USB jumper** route recalculates when **Standoff** changes. It solved at 12, 13, 14 and 15 mm with the same 35 mm flexible length. The standalone STEP preserves the installed shape and coordinates at 15 mm.

### WiFi adapter without the jumper

[Assembly with WiFi adapter](ampminer-stack-wifi.sc) · [Installed view](ampminer-stack-wifi.png) · [USB1 detail](ampminer-wifi-detail.png) · [Adapter STEP](../../3d/USB-WiFi-Nano.step) · [Adapter preview](usb-wifi-nano.png)

The nano adapter uses the supplied photo and the 20 × 14 × 7 mm overall dimensions from the [NETGEAR A6150 datasheet](https://www.netgear.com/images/datasheet/networking/WiFi-Adapters/A6150.pdf#page=3). The specific product is unconfirmed. The modeled plug follows the [USB Type-A interface drawing](https://www.usb.org/sites/default/files/CabConn20.pdf#page=35) with details fitted to USB1. The housing and contact geometry are estimates for checking fit.

The plug extends 7.45 mm into the short USB1 receptacle, leaving 0.05 mm to the modeled stop. The adapter projects 12.55 mm from the socket mouth and **12.34 mm past the Ampminer PCB edge**. Allow for real plug and socket tolerances when sizing a case. SolidCraft found no interference between the adapter and the assembly at the saved 15 mm standoff setting. The rigid USB1 joint carried the adapter with the upper board in a separate 12 mm test.

The adapter is embedded in this assembly. The Ampminer board remains linked to the project STEP. The stack variants use the same board and mounting hardware.

### Without the WiFi adapter

[SolidCraft assembly](ampminer-stack-linked.sc) · [Linked Ampminer STEP](../../ampminer-hat.step) · [Preview](ampminer-stack-linked.png)

The upper PCB now has a straight edge above the stacked LED, following the outline change in commit `4f2201f`. The 10 mm housing clears the PCB by 5.025 mm with the saved 15 mm standoffs and by 2.025 mm with 12 mm standoffs. The measurements include the modeled 0.025 mm lower mounting lands. The five mounting centers and all 16 joints are unchanged.

The Ampminer component links to `../../ampminer-hat.step`. After exporting a new mechanical STEP to that path with the same datum and model substitutions, use **Update Links** in SolidCraft. Verify hole positions and screw seating if the mounting pattern or PCB thickness changes. The current export uses the [N16R8 model](../../3d/ESP32-S3-WROOM-1U-N16R8.step) directly. Internal copper fills are excluded.

J4 and J6 share the [six-pin power connector STEP](../../3d/CONN-TH_50362462.step). Each black housing and its six silver contacts are separate solids. The contact names follow the KiCad pad numbers. For KiCad CLI exports, keep the STEP beside the original VRML model and use `--subst-models`. This preserves the [two colors in SolidCraft](ampminer-power-connectors.png). The earlier export adjustments for L5, C65, Q2 and D6 still apply.

### Previous assembly with the LED cutout

[SolidCraft assembly with fasteners](ampminer-stack-fastened.sc) · [Top view](ampminer-stack-fastened.png) · [Underside](ampminer-stack-fastened-bottom.png)

All five mounting positions have an [M3 × 6 mm Phillips pan head screw](M3x6-Phillips-pan.step) above the Ampminer PCB and an [M3 hex nut](M3-hex-nut.step) under the Amlogic PCB. The screws and nuts bear directly on the boards without washers. The 15 mm standoffs, 6 mm studs and 7 mm assumed tap depth are unchanged.

| Fit at H1–H5 | Nominal dimension |
| --- | ---: |
| Screw engagement through 1.51 mm Ampminer PCB | 4.49 mm |
| Space below screw tip in tapped hole | 2.51 mm |
| Nut thickness | 2.40 mm |
| Stud projection past nut | 1.95 mm |

The head profile uses a [5.6 mm diameter and 2.4 mm crown height](https://www.yaxiio.com/en/tools/screw-size-chart/m3) with a simplified tapered Phillips recess. The screws use modeled M3 × 0.5 threads with a 6g external fit. The SolidCraft library nuts measure 5.5 mm across flats. Verify the physical fit through the 3 mm bores and allow space for the tool near H5.

The screws follow the Ampminer and the nuts stay with the controlboard. Both 15 mm and 12 mm **Standoff** settings preserved the engagement and stud projection at all five locations. The saved assembly contains 1,453 closed bodies and 16 joints without conflicts. SolidCraft found no screw interference with the Ampminer PCB. The ten earlier imported-body repair warnings remain.

The nut bodies clear nearby components at all five locations. The modeled nut and stud have nominal matching M3 × 0.5 threads. SolidCraft timed out on the detailed thread interference check for the representative nut and stud at H1. Treat their fit as nominal.

### Earlier stack with standoffs only

[SolidCraft stack with five M3 standoffs](ampminer-stack-M3.sc) · [Preview](ampminer-stack-M3.png) · [Single threaded standoff STEP](M3-15mm-6mm-standoff.step)

Five instances of one native SolidCraft component sit on H1–H5. Each has a 15 mm hex body and a 6 mm male stud pointing down through the Amlogic PCB. Both ends have modeled M3 × 0.5 threads. The assumed width across flats is 5.5 mm and the assumed blind tapped depth is 7 mm. The gold color distinguishes the hardware. Nuts, washers and top screws are omitted.

Change **Standoff** to resize all five bodies and move the upper board with them. **HexAF**, **StudLength** and **TapDepth** control the other dimensions. A separate check at 12 mm body length and 5 mm across flats verified that all five instances updated with the board height.

The mounting lands add 0.025 mm to the body length, giving 15.025 mm between PCB planes. The vertical gap between the power socket housings and the measured capacitor tops is about 4.25 mm before plugging in cables. Each stud extends 4.35 mm beyond the lower mounting land. The 3 mm stud envelopes clear the nominal board geometry, but H1–H4 have zero nominal diametral allowance. Check the stud fit and space for retaining nuts underneath.

The assembly reopened with 1,443 closed bodies and no joint conflicts. The ten existing imported-body repair warnings are unchanged.

### Earlier spacing study without hardware

[Adjustable SolidCraft assembly](ampminer-stack-rev4.sc) · [Ampminer STEP](../../ampminer-hat.step) · [Stack preview](ampminer-stack-rev4.png)

Edit **Standoff** in SolidCraft's parameters to change the distance from the top of the Amlogic PCB to the underside of the Ampminer PCB. The saved trial is **12 mm**. The Amlogic revision 4 board is fixed. The Ampminer moves along Z on the **Standoff height** slider. Editing the parameter keeps the joint linked to it. The slider accepts 0–30 mm and allows interference. Both STEP models are embedded snapshots.

All five mounting centers match within 0.01 mm. A 5.5 mm diameter cylindrical spacer envelope cleared the modeled parts between the boards at each hole. The assembly omits physical fasteners. The front LED housing uses the measured 10 mm installed height.

| PCB gap | Ampminer J6 over EC2 and J4 over EC3 | Other checks |
| --- | --- | --- |
| 10 mm | Both power sockets intersect the capacitor tops | The LED and Ethernet cutouts clear |
| 11 mm | 0.225 mm clearance | Little room for part height variation |
| 12 mm | 1.225 mm clearance | Closest pair is the Ethernet shield and Ampminer cutout at 0.97 mm |
| 13 mm | 2.225 mm clearance | Ethernet side clearance stays at 0.97 mm |

These are nominal distances between STEP solids. The measured capacitor height is 12.57 mm above the Amlogic PCB. At the overlap the socket housings sit 1.795 mm above the Ampminer underside, so the nominal clearance in mm is **Standoff − 10.775**. The contact height has no allowance for tolerances. Check with the power plugs seated and allow for solder, hardware, board flex and component tolerances. The hidden UART header J15, DNP parts, mating plugs and cables are excluded.

The export uses the saved PCB with origin (76.1886, 149.6292) mm and reversed KiCad Y. The board and library footprint both use the updated [U8 model](../../3d/ESP32-S3-WROOM-1U.step). A temporary export copy substituted the matching six-pin connector from the source controlboard STEP for the J4 and J6 VRML models, used package envelopes for D6, Q2 and C65, and retained only the on-board IHLP2020CZ model for L5. A direct KiCad export will need these substitutions again. Placement and routing are unchanged.

SolidCraft reopened all 1,438 bodies closed. Ten imported bodies report repair warnings for direct modeling, including the power connectors. The clearance checks used the original STEP solids in OpenCascade. Changing the parameter to 13 mm moved only the upper board by 1 mm in a separate validation run.

## Revision 4

The measured **12.57 mm** installed height is applied to both EC2 and EC3. The straight can walls are extended and the polarity markings are flush with the lids. The leads, bases, board datum, hole pattern and measured LED height are unchanged. The [previous stack](ampminer-stack.sc) uses the earlier 12.415 mm capacitor envelope.

## Revision 3

The installed stacked LED housing measures **10.0 mm from the top PCB surface to the top of the housing**. The 1.75 mm gap underneath remains a photo estimate and is included in the overall height. The earlier renders show revision 2. All five mounting holes and the PCB outline are unchanged. The native revision 3 file reopened with 1,024 closed bodies and the measured 10.0 mm installed height.

![Revision 2 with Ethernet facing forward](amlogic-v1.1-rev2.png)

## Mounting geometry

The PCB is 110 × 100 × 1.6 mm. The DXF and STEP agree on all five hole locations. The older measurement worksheet lists 109.56 mm for the width. Verify that dimension before using an edge to locate the board in a tight enclosure.

| Ampminer hole | X (mm) | Y (mm) | Controlboard bore (mm) |
| --- | ---: | ---: | ---: |
| H1 | 104.46 | 67.00 | 3.00 |
| H2 | 104.50 | 6.20 | 3.00 |
| H3 | 4.81 | 53.65 | 3.00 |
| H4 | 4.75 | 7.00 | 3.00 |
| H5 | 69.50 | 11.89 | 3.50 |

## Revision 2

IMG_1335 shows the underside, IMG_1336 looks into the front connectors, and IMG_1337 looks down at the component side with a ruler. The last image shows a populated six-pin J2. The [earlier model](amlogic-v1.1.sc) represents a board with J2 unpopulated. Both files use the same reference frame. The model revision number is independent of the physical PCB revision V1.1.

- The underside and top photos were registered to the five mounting holes. Front-view heights were estimated with the supplied Ethernet shield dimensions and the board as references. The photos do not establish manufacturing tolerances.
- The red and green indicator centerline moved from X = 84.55 to 87.00 mm, consistent with the four underside pins. The housing is raised above the PCB. Revision 2 used a 12.0 mm estimate, superseded by the measurement in revision 3. The original model predicted an interference at 10 mm because the LED was too far left. **The revised LED clears the Ampminer cutout by about 0.78 mm horizontally.**
- S1 and S2 centers are now at X = 39.40 and 78.05 mm. The switch faces, unequal plungers, leads, J5 opening, lights, contacts and locating posts follow the new front and bottom views. Connector details are simplified. The J5 outer envelope still comes from the source STEP.
- The model includes underside ceramic capacitors, the FB2 group, passive banks, mounting lands, exposed edge strips and connector tails. Larger underside capacitors project an estimated 1.75 mm below the board. The lowest modeled part is a J1 tail at 1.90 mm below the underside. Allow additional room for solder and physical tolerances. Pin lengths and drill sizes are approximate. Do not use these details as a drill file or mating connector design.
- The J1 and CH0 through-hole rows were aligned to the photographed board. The six-pin power connector uses the source model without its two unsupported locating posts. The four fan headers use the saved HC-2510-4AW dimensions, 2.54 mm pitch and estimated 3.11 mm rear overhang. The eight open holes and eight filled lands of the alternate fan connector pattern are represented.
- The original library solids replace three invalid imported solids at EC2, EC3 and J6. The remaining package heights, solder joints, small passive population and connector details are approximate or incomplete. Cables, plugs and standoffs are excluded.

![Underside with through-hole tails and passive banks](amlogic-v1.1-rev2-bottom.png)

## Fit check with the external antenna module

[Detailed U8 model](../../3d/ESP32-S3-WROOM-1U-N16R8.step) · [Module preview](../ESP32-S3-WROOM-1U-N16R8.png)

The detailed model uses [Espressif’s module STEP](https://www.espressif.com/sites/default/files/3dmodel/ESP32-S3-WROOM-1U%203D%20Model.STEP) with the assembly translated by (−9, −9.6, 0) mm to center it on the footprint. The exposed connector is included. A mated cable is excluded. Use unit scale, zero offset and zero extra rotation. All 40 perimeter pad positions were checked against the local footprint. A temporary KiCad export retained 231 valid solids. The module occupies Y = 15.6292 to 34.8292 mm in the controlboard datum. J5 ends at Y = 13.65 mm, leaving **1.98 mm of nominal plan clearance** independent of board separation. Standoff length is undecided.

### Historical trial with the longer WROOM-1 model

The saved Ampminer PCB was exported using the Backplane KiCad CLI with an origin of (76.1886, 149.6292) mm and the KiCad Y axis reversed in CAD. The maximum mounting-center discrepancy was below 0.01 mm. The fit check used parallel boards and a gap measured from the controlboard top surface to the underside of the Ampminer PCB.

| Trial gap | Results for the modeled parts |
| --- | --- |
| 10 mm | The LED clears its cutout. The exported U8 model intersects J5. |
| 11 mm | The exported U8 model intersects J5. Check the module mismatch below. |
| 12 mm | No interference detected. The exported U8 model clears J5 by 0.345 mm. The PCB cutout clears J5 by about 0.97 mm. |
| 13 mm | No interference detected among the exported parts. |

These trials used the longer ESP32-S3-WROOM-1 model. The WROOM-1U verification above supersedes the reported U8 clash. The KiCad export also omitted four VRML instances and placed five solids far outside the board. These results are a screening check only. Confirm the actual board spacing, Ethernet height and connector tail clearances on hardware.

The generated STEP reopened as 1,024 valid solids in 132 named groups. SolidCraft reported six connector edge-tolerance warnings, with a maximum gap of about 0.0143 mm. All 1,024 bodies were closed when the native file was read back. The native design is an imported base feature. Edit the CadQuery source to regenerate package positions or heights. Pairwise volume checks found no internal intersections over 0.000001 mm³.

## Rebuild

Run from the repository root in a Python 3.12 environment. Both input files and the local 3d library must be present. The builder uses the instance ordering of this specific STEP export.

```sh
python -m pip install cadquery==2.8.0 ezdxf==1.4.5
python doc/amlogic/build.py
python doc/amlogic/build.py --no-j2
```

The first build generates amlogic-v1.1-rev4.step with J2 installed. The optional last command generates amlogic-v1.1-rev4-no-j2.step for the other population. The SolidCraft file and renders are separate exports and must be refreshed after a geometry change.
