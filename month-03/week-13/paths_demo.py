from pathlib import Path


week_dir = Path(__file__).resolve().parent
repo_root = week_dir.parent.parent
guided_input_dir = week_dir / "data" / "raw" / "lga_points"
guided_output_dir = repo_root / "data" / "processed" / "lga_points"
challenge_input_dir = week_dir / "data" / "raw" / "challenge_points"

print("Week 13 folder:", week_dir)
print("Repository root:", repo_root)
print("Guided input folder:", guided_input_dir)
print("Guided output folder:", guided_output_dir)
print("Challenge input folder:", challenge_input_dir)

print("\nGuided CSV files:")
for path in sorted(guided_input_dir.glob("*.csv")):
    print("-", path.name)

print("\nChallenge CSV files:")
for path in sorted(challenge_input_dir.glob("*.csv")):
    print("-", path.name)
