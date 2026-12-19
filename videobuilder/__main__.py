import argparse
from pathlib import Path
import sys

from videobuilder.converter.video_converter import VideoConverter


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert an .mp4 video into a sequence of raw RGB (RGB888) images."
    )
    parser.add_argument("input", type=Path, help="Path to the input .mp4 video file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output directory (default: <input_stem>_rawrgb)",
    )
    parser.add_argument("--width", type=int, default=None, help="Target frame width")
    parser.add_argument("--height", type=int, default=None, help="Target frame height")
    parser.add_argument("--fps", type=float, default=None, help="Target frame rate (FPS)")
    parser.add_argument(
        "--prefix",
        type=str,
        default="frame",
        help="Filename prefix for output frames (default: frame)",
    )

    args = parser.parse_args()

    if (args.width is None) != (args.height is None):
        parser.error("Both --width and --height must be provided together.")

    if args.fps is not None and args.fps <= 0:
        parser.error("--fps must be greater than 0.")

    size = (args.width, args.height) if args.width is not None and args.height is not None else None
    output_dir = args.output if args.output is not None else Path(f"{args.input.stem}_rawrgb")

    try:
        converter = VideoConverter(args.input, size=size, fps=args.fps)
        info = converter.get_video_info()
        written = converter.save_frames(output_dir, prefix=args.prefix)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    out_width, out_height = size if size is not None else (info["width"], info["height"])
    print(f"Wrote {len(written)} frame(s) ({out_width}x{out_height} RGB888) to {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
