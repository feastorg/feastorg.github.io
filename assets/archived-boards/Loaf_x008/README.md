# Loaf_x008 outputs

[Loaf_x008](https://github.com/feastorg/Loaf_x008) is archived and was never
set up to publish its own outputs, so this site keeps them. No other board
keeps files here: every other board publishes from its own repository.

`scripts/generate_hardware_index.py` reads `outputs.json` and uses these files
only where the board's own site and repository have none.

Made from Loaf_x008 commit `819e6bcb958451eab68f6f5202121c2bbb9989d7` with
kicad-cli 10.0.8, on 2026-12-13:

```sh
B=hardware/BREAD_Loaf.kicad_pcb
S=hardware/BREAD_Loaf.kicad_sch
kicad-cli pcb render --side top --quality basic --width 1600 --height 1000 --zoom 1.2 -o board_top.png $B
kicad-cli pcb render --side bottom --quality basic --width 1600 --height 1000 --zoom 1.2 -o board_bottom.png $B
kicad-cli sch export pdf -o Schematic.pdf $S
kicad-cli pcb export pdf --mode-single --scale 0 --layers Edge.Cuts,F.Cu,F.Mask,F.Silkscreen -o top.pdf $B
kicad-cli pcb export pdf --mode-single --scale 0 --mirror --layers Edge.Cuts,B.Cu,B.Mask,B.Silkscreen -o bottom.pdf $B
pdfunite top.pdf bottom.pdf PCB.pdf
kicad-cli sch export bom --group-by Value,Footprint -o Loaf_x008-bom.csv $S
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o gerbers/ $B
kicad-cli pcb export drill --excellon-separate-th -o gerbers/ $B
(cd gerbers && zip -X ../Loaf_x008_gerbers.zip *)
```

The board was laid out in KiCad 6 and has not been rechecked; the Gerbers are
a record of the design, not a tested fabrication set.
