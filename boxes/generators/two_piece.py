# Copyright (C) 2013-2018 Florian Festi
#
#   This program is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
#
#   This program is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details.
#
#   You should have received a copy of the GNU General Public License
#   along with this program.  If not, see <http://www.gnu.org/licenses/>.

from boxes import *


class TwoPiece(Boxes):
    """A two piece box where top slips over the bottom half to form the enclosure."""

    description = """
Set *hi* larger than *h* to leave gap between the inner and outer shell. This can be used to make opening the box easier. Set *hi* smaller to only have a small inner ridge that will allow the content to be more visible after opening.

![Bottom view](static/samples/TwoPiece2.jpg)
"""

    ui_group = "Box"

    def __init__(self) -> None:
        Boxes.__init__(self)
        self.buildArgParser("x", "y", "h", "hi", "outside")
        self.addSettingsArgs(edges.FingerJointSettings, finger=2.0, space=2.0)

        self.argparser.add_argument(
            "--play",  action="store", type=float, default=0.15,
            help="play between the two parts as multiple of the wall thickness")

        self.argparser.add_argument(
            "--window_width",  action="store", type=float, default=0,
            help="width of window/hole on lid sides (0 = no window)")

        self.argparser.add_argument(
            "--window_height",  action="store", type=float, default=0,
            help="height of window/hole on lid sides (0 = no window)")

        self.argparser.add_argument(
            "--window_side1",  action="store", type=boolarg, default=True,
            help="enable window on side 1 (front X wall)")

        self.argparser.add_argument(
            "--window_side2",  action="store", type=boolarg, default=True,
            help="enable window on side 2 (left Y wall)")

        self.argparser.add_argument(
            "--window_side3",  action="store", type=boolarg, default=True,
            help="enable window on side 3 (back X wall)")

        self.argparser.add_argument(
            "--window_side4",  action="store", type=boolarg, default=True,
            help="enable window on side 4 (right Y wall)")

        self.argparser.add_argument(
            "--extend_corners",  action="store", type=boolarg, default=False,
            help="extend windows around corners to connect with adjacent windows")

        self.argparser.add_argument(
            "--merged_plate",  action="store", type=boolarg, default=False,
            help="merge bottom and lid plates into single piece with both finger joint patterns")

    def window_callback(self, width, height, extend_left=False, extend_right=False):
        """Callback to add centered rectangular window/hole with optional corner extensions

        Args:
            width: Width of the wall
            height: Height of the wall
            extend_left: Extend window to the left edge (connects to adjacent window)
            extend_right: Extend window to the right edge (connects to adjacent window)
        """
        if self.window_width > 0 and self.window_height > 0:
            t = self.thickness

            # Calculate base window dimensions and position
            x_offset = (width - self.window_width) / 2
            y_offset = (height - self.window_height) / 2

            window_width = self.window_width
            window_x_center = x_offset + window_width/2

            # Extend to edges if connecting to adjacent windows
            if self.extend_corners:
                if extend_left:
                    # Extend to left edge (add thickness to go around corner)
                    extension = x_offset + t
                    window_width += extension
                    window_x_center -= extension / 2

                if extend_right:
                    # Extend to right edge (add thickness to go around corner)
                    extension = x_offset + t
                    window_width += extension
                    window_x_center += extension / 2

            # Draw rectangular cutout
            self.rectangularHole(window_x_center,
                                y_offset + self.window_height/2,
                                window_width,
                                self.window_height)

    def render(self):
        # adjust to the variables you want in the local scope
        x, y, h = self.x, self.y, self.h
        hi = self.hi or self.h
        t = self.thickness
        p = self.play * t

        if self.outside:
            x -= 4*t + 2*p
            y -= 4*t + 2*p
            h -= 2 * t
            hi -= 2 * t

        # Adjust h edge with play
        self.edges["f"].settings.setValues(t, False, edge_width=self.edges["f"].settings.edge_width + p)

        for i in range(2):
            d = i * 2 * (t+p)
            height = [hi, h][i]

            # Only add windows to the lid (outer part, i==1)
            if i == 1:
                # Check if any windows are enabled
                has_windows = self.window_width > 0 and self.window_height > 0

                with self.saved_context():
                    # Side 1: Front X wall (connects to side 4 on left, side 2 on right)
                    if has_windows and self.window_side1:
                        extend_left = self.window_side4  # Connect to side 4
                        extend_right = self.window_side2  # Connect to side 2
                        self.rectangularWall(x+d, height, "eFeF",
                                           callback=[lambda w=x+d, h=height, el=extend_left, er=extend_right:
                                                    self.window_callback(w, h, el, er)],
                                           move="right")
                    else:
                        self.rectangularWall(x+d, height, "eFeF", move="right")

                    # Side 2: Left Y wall (connects to side 1 on left, side 3 on right)
                    if has_windows and self.window_side2:
                        extend_left = self.window_side1  # Connect to side 1
                        extend_right = self.window_side3  # Connect to side 3
                        self.rectangularWall(y+d, height, "ffef",
                                           callback=[lambda w=y+d, h=height, el=extend_left, er=extend_right:
                                                    self.window_callback(w, h, el, er)],
                                           move="right")
                    else:
                        self.rectangularWall(y+d, height, "ffef", move="right")

                    # Side 3: Back X wall (connects to side 2 on left, side 4 on right)
                    if has_windows and self.window_side3:
                        extend_left = self.window_side2  # Connect to side 2
                        extend_right = self.window_side4  # Connect to side 4
                        self.rectangularWall(x+d, height, "eFeF",
                                           callback=[lambda w=x+d, h=height, el=extend_left, er=extend_right:
                                                    self.window_callback(w, h, el, er)],
                                           move="right")
                    else:
                        self.rectangularWall(x+d, height, "eFeF", move="right")

                    # Side 4: Right Y wall (connects to side 3 on left, side 1 on right)
                    if has_windows and self.window_side4:
                        extend_left = self.window_side3  # Connect to side 3
                        extend_right = self.window_side1  # Connect to side 1
                        self.rectangularWall(y+d, height, "ffef",
                                           callback=[lambda w=y+d, h=height, el=extend_left, er=extend_right:
                                                    self.window_callback(w, h, el, er)],
                                           move="right")
                    else:
                        self.rectangularWall(y+d, height, "ffef", move="right")
            else:
                with self.saved_context():
                    self.rectangularWall(x+d, height, "eFeF", move="right")
                    self.rectangularWall(y+d, height, "ffef", move="right")
                    self.rectangularWall(x+d, height, "eFeF", move="right")
                    self.rectangularWall(y+d, height, "ffef", move="right")
            self.rectangularWall(y, height, "ffef", move="up only")

        if self.merged_plate:
            # Draw the merged plate with both edge patterns
            # Get edge settings for proper positioning
            t = self.thickness
            f_edge = self.edges["F"]

            # Draw the outer rectangle with finger joints on two opposite sides
            self.rectangularWall(x+d, y+2*d, "eFeF", bedBolts=None, move="right")

            # Now manually draw the finger holes that would be on the inner (bottom) plate
            # The 'h' edge draws finger holes at a specific offset from the edge
            dist = f_edge.settings.edge_width

            # Calculate the offset to position finger holes correctly
            # We need to go back to where the rectangle was drawn
            overallwidth = x + 2 * d

            with self.saved_context():
                # Move back to the start of the rectangle we just drew
                self.moveTo(-overallwidth, -d-f_edge.spacing()/2)

                # Move to the inner rectangle position (accounting for edge spacing)
                self.moveTo(f_edge.spacing(), f_edge.spacing())

                # Center the inner finger holes - the outer plate is x+d by y+2*d
                # The inner plate is x by y, so offset to center it
                self.moveTo(d/2, d)

                # Now position for bottom edge finger holes
                self.moveTo(0, dist + t/2)
                # Draw finger holes along bottom edge (parallel to x axis)
                self.fingerHolesAt(0, 0, x, angle=0)

                # Draw finger holes along top edge (parallel to x axis)
                self.moveTo(0, y+d/2)
                self.fingerHolesAt(0, 0, x, angle=0)
            self.rectangularWall(x+2*d, y+2*d, "eeee", bedBolts=None, move="right")
        else:
            # Original behavior: separate plates
            self.rectangularWall(x, y, "hhhh", bedBolts=None, move="right")
            self.rectangularWall(x+d, y+d, "FFFF", bedBolts=None, move="right")
