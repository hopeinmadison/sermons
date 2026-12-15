# resources/

Files a tool's settings point at, one folder a tool: `resources/<tool>/`. For a tool the
church made for itself, the folder is `resources/custom-<name>/`.

A tool that needs more than words keeps it here: example slides that show the church's
design language (`resources/slide-designed/`), a background picture or a font for plain
slides (`resources/slide-plain/`). The tool's settings in `config/<tool>.toml` name the
files.

Everything here is public once it is pushed, and it travels with the church's folder, so
another machine or another agent has the same examples to work from. Keep pictures small
(a few hundred kilobytes each). Recordings never go here: they stay in `work/`, which is
not pushed.
