from __future__ import annotations

import json


def arguments(parser) -> None:
    parser.add_argument("--from", dest="base", default=None, help="the law to start from, by the first characters of its id")
    parser.add_argument("--file", default=None, help="a law's spec in a file, in place of --from")
    parser.add_argument("--set", action="append", default=[], metavar="TERM=WEIGHT", help="a term's weight, added if the law has no such term; TERM:k=4=WEIGHT gives its k")
    parser.add_argument("--drop", action="append", default=[], metavar="TERM", help="take a term out")
    parser.add_argument("--temperature", type=float, default=None, help="T, which is 1/beta")
    parser.add_argument("--beta", type=float, default=None)
    parser.add_argument("--swap", type=float, default=None, help="the share of the moves that swap two edges' ends")
    parser.add_argument("--locality", type=float, default=None)
    parser.add_argument("--sizes", default=None, help="e.g. 64,256,1024")
    parser.add_argument("--starts", default=None, help="e.g. empty,random; every start without it")
    parser.add_argument("--seeds", type=int, default=1)
    parser.add_argument("--cool-from", type=float, default=None, metavar="BETA", help="begin each run hotter, at this beta, and cool to the law's own; how a law is run, no part of its name")
    parser.add_argument("--cool-over", type=int, default=None, metavar="SWEEPS", help="the sweeps the cooling takes")
    parser.add_argument("--no-films", action="store_true")
    parser.add_argument("--note", default="")
    parser.add_argument("--show", action="store_true", help="print the law and what is known of it before any run; nothing is saved")
    parser.add_argument("--list", action="store_true", help="every hand-crafted law of this folder, its runs and films")
    parser.add_argument("--stop", default=None, metavar="LAW", help="let a hand-crafted law's queued runs go")


def command(repo, args, read_file) -> tuple[int, str]:
    from graph_scale_dynamics.operations import hand_crafted
    try:
        if args.stop:
            return 0, hand_crafted.stop(repo, args.stop)["said"]
        if args.list or not (args.base or args.file):
            return 0, hand_crafted.words(hand_crafted.reading(repo))
        spec = hand_crafted.edited(read_file(args.file) if args.file else hand_crafted.reading(repo, args.base)["base"]["spec"],
                                   weights=args.set, drop=args.drop, beta=args.beta if args.temperature is None else 1.0 / args.temperature,
                                   swap=args.swap, locality=args.locality)
        found = hand_crafted.checked(repo, spec)
        if found["problems"]:
            raise ValueError("; ".join(found["problems"]))
        if args.show:
            return 0, json.dumps(found, indent=2, sort_keys=True)
        done = hand_crafted.press(repo, {
            "from": args.base, "spec": spec, "seeds": args.seeds, "films": not args.no_films, "note": args.note,
            "sizes": None if args.sizes is None else [int(n) for n in args.sizes.split(",")],
            "starts": None if args.starts is None else args.starts.split(","),
            "cooling": None if args.cool_from is None and args.cool_over is None else {"from_beta": args.cool_from, "over_sweeps": args.cool_over}})
    except (ValueError, ZeroDivisionError) as exc:
        return 2, f"refused: {exc}"
    return 0, f"{done['law']}\n{', '.join(done['changed']) or 'unchanged'}\n{done['said']}"


__all__ = ["arguments", "command"]
