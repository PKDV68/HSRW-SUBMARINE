---
title: The maths of Isurus, animated
date: 2026-12-04
draft: true
image: videos/ep1.webp
image_alt: Title frame of the first episode, The maths of a submarine, with the Isurus hull and the equation effective mass times acceleration equals thrust minus resistance
summary: Four short animated episodes explain the physics behind our submarine, from hull drag and propeller thrust to stability and the bollard-pull tow point. You can watch them all on our website.
---
Isurus, the human-powered submarine our team is building for the Ship Tank Trials (STT) 2027 at the QinetiQ Haslar tank in Gosport, UK, is designed with a simulator that predicts how fast it will be in each race event. Until now that maths lived in code and spreadsheets. This week we published it as four short animated episodes, between one and a half and three minutes long, that anyone can watch on our website.

The first episode walks through every formula in the simulator. It starts from Newton's second law and shows the resistance of the hull, why a flooded submarine accelerates as if it weighed 454 kg instead of 122 kg, and how the propeller and the pilot share the work. The second episode uses the simulator to test three design decisions: the pitch of the propeller, the shape of the tail hub and the size of the rudders. The third explains why the propeller torque wants to roll the hull and how much stability Isurus needs to stay upright, and the fourth shows how the tow point for the bollard-pull event works and why a slack line is the real danger.

Every number in the videos comes from our simulator, which is not calibrated with pool data yet. The results are predictions that we will check in our first pool tests, and they already changed our plans, for example the stability target for the hull and a faired tail cone for the racing runs.

The episodes are made in Python with Manim, the animation library behind the 3Blue1Brown videos, and we host them ourselves, so watching them sets no cookies. We made them because explaining the engineering clearly matters to the STT judges, to our sponsors and to every new team member who joins us.

Thank you for watching, and if you have questions about the physics or want to help us test these predictions, get in touch.

PS: All four episodes are at [hsrwsubmarine.de/videos](/videos/), and the simulator itself is at [hsrwsubmarine.de/sim](/sim/).
