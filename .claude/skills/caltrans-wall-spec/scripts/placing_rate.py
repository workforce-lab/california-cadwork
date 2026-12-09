"""Can this concrete go into the wall forms at this rate? Pressure of fresh concrete by ACI 347R-14.

    python -I .claude/skills/caltrans-wall-spec/scripts/placing_rate.py --project FOLDER/project.json --temp 25 --cc 1.4 --rate 1.5
    python -I .claude/skills/caltrans-wall-spec/scripts/placing_rate.py --height 8.5 --temp 25 --cc 1.4 --rate 1.5

    --project the project file of the wall: the height and design pressure come from it

    --temp    concrete temperature at placing, deg C                        (default 15)
    --rate    rate of placing, m of wall height per hour                   (default 1.2)
    --cc      chemistry coefficient of ACI 347R-14, Table 4.2.2.1a(b):     (default 1.2)
                1.0  Type I, II or III cement, no retarder
                1.2  the same with a retarder; or a blend with less than 40 percent fly ash
                     or 70 percent slag, no retarder
                1.4  such a blend with a retarder; or a blend with more fly ash or slag, no retarder
                1.5  a blend with more fly ash or slag, with a retarder
              A retarder is any admixture that delays setting, a high-range water reducer included.
    --height  height of the placement, m                    (default: the tallest placement of the project file)
    --cw      unit weight coefficient, 1.0 for concrete of 2,240 to 2,400 kg/m3 (default 1.0)
    --design  design pressure of the forms, kPa        (default: the project file, else the typical 62)

The defaults of --temp, --rate and --cc are the typical values of design.TYPICAL, and a project file
overrides them. The answer says whether the condition stays at or under the design pressure, and the
fastest rate that does.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if "--project" in sys.argv:                      # design.py reads the project file when it is imported
    os.environ["WALL_FORMS_PROJECT"] = os.path.abspath(sys.argv[sys.argv.index("--project") + 1])
import design as D


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project")
    ap.add_argument("--design", type=float, default=D.P["p_design"])
    ap.add_argument("--temp", type=float, default=D.P["T_c"])
    ap.add_argument("--rate", type=float, default=D.P["R"])
    ap.add_argument("--cc", type=float, default=D.P["Cc"])
    ap.add_argument("--cw", type=float, default=D.P["Cw"])
    ap.add_argument("--height", type=float, default=D.P.get("H_placement_max"))
    a = ap.parse_args()
    if a.height is None:
        ap.error("give --height, or --project with the project file of the wall")
    cap = a.design
    p = D.ccp_wall(a.temp, a.rate, a.cc, a.cw, a.height, D.P["gamma_c"])
    head = D.P["gamma_c"] * a.height
    print("placement %.2f m high, concrete at %.0f deg C, Cc %.1f, Cw %.1f, placed at %.2f m/h" % (a.height, a.temp, a.cc, a.cw, a.rate))
    print("pressure by ACI 347R-14: %.1f kPa   (liquid head at the base: %.0f kPa)" % (p, head))
    print("the forms are built for: %.0f kPa" % cap)
    # fastest rate that keeps the pressure at or under the design pressure, to 0.05 m/h
    best = None
    r = 0.05
    while r <= 4.5 + 1e-9:
        if D.ccp_wall(a.temp, r, a.cc, a.cw, a.height, D.P["gamma_c"]) <= cap + 1e-9:
            best = r
        r += 0.05
    if p <= cap + 1e-9:
        print("OK: within the design pressure (%.0f percent of it)." % (100 * p / cap))
    else:
        print("NOT OK: %.1f kPa is over the design pressure." % p)
    if best is None:
        print("No rate of placing keeps this concrete at this temperature within %.0f kPa." % cap)
    else:
        print("Fastest rate within %.0f kPa at this temperature and mix: %.2f m/h." % (cap, best))
    print("Valid for slump of 175 mm or less and internal vibration no deeper than 1.2 m. With self-consolidating")
    print("concrete or pumping from the base the form takes the full liquid head, so these forms do not apply.")
    sys.exit(0 if p <= cap + 1e-9 else 1)


if __name__ == "__main__":
    main()
