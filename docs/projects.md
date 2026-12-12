# Project management

In _I2C Commander_ you always operate within a context of some project. 
Normally a project is per a particular slave device, though that might be
expanded in the future. I2CC automatically saves it state either in a
global persistent application context in files `~/.i2cc/config.json` and
`~/.i2cc/state.json` or in the project specific files. For example current 
window geometry, whether certain panels are visible or not and so on is 
stored in the `state.json` file. Things that are configurable in the
Settings dialog, such font family and its size for the UI are stored in 
the `config.json` file.

A project stored in a folder under the `~/.i2cc/projects/` directory, and 
it stores all register definitions, code for custom commands and their
history, content of "Output Console", project notes and so on. A project
can be exported into a file by going to menu _"File -> Export Project to 
File"_. This single file can then be shared with someone else and imported
into another instance of I2CC using menu _"File -> Import Project from 
File"_.

Projects can also be imported from arbitrary URLs.
Menu _"File -> Download Project from URL"_

![](images/download-project-url.png)

Critically "official" projects are maintained in the `projects` branch
in I2CC github repository [https://github.com/Brainless-Software/i2cc/tree/projects](https://github.com/Brainless-Software/i2cc/tree/projects).
You can access them by the way of menu _"File -> Download Official Project"_.

![](images/download-official-project-window.png)

They provide curated register definitions and/or custom functions for 
a number of embedded devices.

Note that downloading these official projects from github might fail 
as github does throttle access to such downloadable files. If that happens,
you will simply need to retry it.
