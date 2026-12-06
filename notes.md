image vs container
image - sealed, read-only package: code, python and everything else needed
container - running copy of image; one image can run many containers; stopping container does not change image

digest safer than tag for rollback
tags like v1.0.0 is just a label and can be moved to diff image later by a user with push access
digest is fingerprint from the images content; if 2 image have same digest, theyre identical and cant make one digest point to something else
when rollback a digest, will get release that we tested with

127.0.0.1 means localonly or inside container only
0.0.0.0 means app has to listen traffic outside container

