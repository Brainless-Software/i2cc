# I2C Commander (I2CC)

![](./docs/images/i2cc-logo.png)

GUI for interfacing with I2C devices

For official documentation see this page "[I2C Commander](https://brainless-software.github.io/i2cc/)".

## Development

```shell
git clone git@github.com:priimak/i2cc.git
cd i2cc/
uv venv -p 3.13
.\.venv\Scripts\activate
uv sync
```

On Linux do `source .venv/bin/activate`

To run _I2C Commander_

```shell
uv run i2cc
```

## Installing as an application

```shell
uv tool install git+https://github.com/priimak/i2cc.git
```

Then to run simply

```shell
i2cc
```

## AI tools disclosure

AI tools were used to:

* Fix up grammar in the documentation.
* Look up information online in Google.
