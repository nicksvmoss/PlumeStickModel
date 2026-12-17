# PlumeStickModel

This script predicts whether a plume on Europa would be visible past the limb (the edge of the disk) at different observation epochs. It assumes the plume was seen on the left or right limb in one reference observation. That sighting limits the plume to a range of possible longitudes. For every other observation, the script works out whether the plume would poke out past the limb, and on which side, for each longitude in that range.

The code uses simple terms for the geometry: the "ball" is Europa and the "stick" is the plume.

## Example Output

<img width="1196" height="374" alt="asdfasdfasfas" src="https://github.com/user-attachments/assets/1494de69-9150-4544-8ec4-0b4c9a724885" />
*Plume at 60° latitude, seen on the left limb at a sub-Earth longitude of 265° (Epoch 4), with predictions for Epochs 5, 6 and 7.*

## How It Works

1. **Cutoff angle.** The script first finds how far the plume must be rotated away from the center of the disk before its tip shows at least one pixel past the limb. For a plume at latitude ψ, the tip sits at radius r = R + h, where R is Europa's radius and h is the plume height. Its distance from the disk center, projected on the sky, has to be at least R + p, where p is the pixel size in km. This gives the cutoff angle c:

> **sin²(c) = [ ((R + p) / r)² − sin²(ψ) ] / cos²(ψ)**

   If the right side is 0 or less, the plume always shows past the limb (c = 0°). If it is 1 or more, the plume can never show a full pixel past the limb (c = 90°).

2. **Possible plume longitudes.** If the plume was seen on the limb at sub-Earth longitude θ, its longitude must lie in one of these ranges:
   - Seen on the right: θ + c to θ + 180° − c
   - Seen on the left: θ + 180° + c to θ + 360° − c

3. **Prediction for each observation.** For every other sub-Earth longitude, the script steps through the possible range (0.1° steps by default) and works out what an observer would see for each plume longitude. If d is the angle from the sub-Earth longitude to the plume longitude (0° to 360°), the result is:

| Condition | Result |
|---|---|
| c < d < 180° − c | Visible on the right limb |
| 180° + c < d < 360° − c | Visible on the left limb |
| Otherwise, facing Earth | In front of the disk, not past the limb |
| Otherwise, facing away | Behind the disk, not visible |

4. **Summary.** Each observation is labeled one of the following:
   - **Definitely visible**: visible on the same side for every possible plume longitude
   - **Definitely not visible**: not visible past the limb for any possible longitude
   - **Maybe**: depends on where the plume actually is. The script prints which longitude ranges give which result.

## Requirements

- Python 3
- `matplotlib`

Install with:

```bash
pip install matplotlib
```

## Usage

Before running, open the script and update the `SETTINGS` block at the top:

| Variable | Description |
|---|---|
| `BALL_DIAMETER_KM` | Diameter of Europa in km (default `3100`). |
| `STICK_LENGTH_KM` | Plume height in km. |
| `PSI` | Plume latitude in degrees. |
| `PIXEL_KM` | Size of one pixel in km. The plume has to show at least this far past the limb to count as visible. |
| `OBSERVATIONS` | Sub-Earth longitudes for each observation, in degrees. |
| `REFERENCE_THETA` | The sub-Earth longitude of the observation where the plume was seen. Must also be in `OBSERVATIONS`. |
| `REFERENCE_SIDE` | Which limb the plume was seen on: `"left"` or `"right"`. |
| `STEP_DEG` | Step size in degrees for the search over possible longitudes. |
| `SAVE_PLOT_AS` | File name for the figure. Set to `None` to skip saving. |

Then run:

```bash
python plume_observability_model.py
```

## Outputs

**Console**
- The possible range of plume longitudes from the reference sighting
- For each other observation, whether the plume is definitely visible, definitely not visible, or maybe visible, with the longitude ranges for each result

**Figure**

One panel per observation, looking down on Europa from above the pole, with Earth at the bottom:

| Color | Meaning |
|---|---|
| Cyan | Visible on the left limb |
| Magenta | Visible on the right limb |
| Blue-grey | In front of the disk |
| Grey | Behind the disk |
| Red outer arcs | Where any plume would poke out for that view |

The inner colored arc shows the possible plume longitudes, colored by what would be seen at each one. The figure is saved to `SAVE_PLOT_AS` and also shown on screen.

## Assumptions and Limitations

- The observer is assumed to be in Europa's equatorial plane (sub-Earth latitude of 0°).
- The plume is treated as a straight line pointing radially outward from the surface.
- Visibility is purely geometric. The script does not account for plume brightness, column density, or detector sensitivity.
- Only one reference sighting is used to limit the plume longitude.
