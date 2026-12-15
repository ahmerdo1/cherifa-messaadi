# Surface studies

The Blender renders use embedded Principled materials with procedural noise, a skin colour attribute, low subsurface weight and layered eye geometry. All pigmentation is estimated. The separate Skin and Wool PNGs are optional synthetic microdetail samples at 1024 and 4096. They are unconnected and lack anatomical landmarks. They are unsuitable as direct unique face bakes. Wool is a material experiment, with no fibre identification from the photo.

Use BaseColor as colour, Roughness and Height as linear data. NormalGL uses positive green up. Check green inversion in a DirectX workflow. Height is a relative bump signal with no calibrated displacement. Use object or triplanar projection on clothing pending unwrap. The body retains source UVs. No full UV overlap audit, baked AO, pore scan, eye scan or groom was produced.
