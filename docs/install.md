# Installation

_I2C Commander_ application is written in pure python 3.13 and can be installed on Windows, Mac or Linux. There are two ways to install it. 

### Download executable binary
First you can download latest binary from
github release page [i2cc/releases](https://github.com/Brainless-Software/i2cc/releases). 
At the moment the only available is AppImage for Linux computers running on x86_64.

* [i2cc-1.0.0-linux-x86_64.AppImage](https://github.com/Brainless-Software/i2cc/releases/download/v1.0.0/i2cc-1.0.0-linux-x86_64.AppImage)

### Installing with Python tools
If executable binary is not available you can install Python tools and use them to install i2cc application.

First install `uv` command line tool

=== "macOS and Linux"

    ```commandline
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

=== "Windows"

    ```commandline
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```

Once `uv` is installed open a PowerShell window on Windows or Terminal on Linux or macOS and type

```commandline
```

Once `uv` is installed run

```commandline
uv tool install --force git+https://github.com/priimak/i2cc.git@release
```

This will install latest release version of _I2C Commander_ (executable i2cc.exe).

If newer version of I2C Commander is available then you can upgrade your previously installed version by running following command in PowerShell/Terminal window.

```commandline
uv tool upgrade i2cc
```

To run _I2C Commander_ simply open PowerShell/Terminal window type `i2cc` and press `Enter`.