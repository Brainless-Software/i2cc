# Accessing devices using high-level register models

Sending low-level register read and write commands on the I2C bus is useful, but registers always have clear specifications
for their fields and how to interpret them. Here is a definition for the OSR register for the BMP581 chip.

![](images/bmp581-osr-register-spec.png)

Let's define this register in I2CC to enable much higher-level access to this chip.

But first, since we are dealing with the BMP581 chip, let's create a project specific to this chip. We do that by going to menu
"_File_" => "_Save Project As_".

![](images/save-project-as.png)

This will copy the currently open project under a new name and open it. This will be reflected in the project label in the
lower left corner.

![](images/new-project-label.png)

There are two ways to define a register. We will do the first one when we need more information upfront. In the _RegList_ tab, click on the "_Define new register_" button.

![](images/define-new-register-main.png)

You will then be prompted to provide how wide is this register going to be, i.e. how many bits it will hold. The choices
are 8, 16, 24 and 32. For our chip, registers are 8-bit wide. So we simply click "_Ok_". 

![](images/define-new-register-width.png)

This will bring us to the
next window "_Create new register_"

![](images/define-new-register-dialog-1.png)

We enter the register name `OSR_CONFIG`, address `0x36` and description, and 
click a couple of times on the "_Add New Field_" button. This gives us
three, so far empty, fields. Now by clicking checkboxes on the left we 
pick bits assigned to each field and give each field a name as per 
manufacturer-provided documentation.

![](images/define-new-register-dialog-2.png)

All fields above are read/write and have numeric types `U3.0`, `U3.0` and `U1.0`, i.e. they are all unsigned fixed-point
numbers with no fractional parts. This symbolic representation of fixed-point numbers is known as 
"[Q number format](https://en.wikipedia.org/wiki/Q_(number_format))." 

Note that Binary Coded Decimal (BCD) type is also supported for any field.

Clicking the `"Desc"` buttons allows us to add descriptions to these fields.

![](images/define-new-register-field-desc.png)

By clicking on the `"Enum"` button, we can also define symbolic names for 
valid values for each field.

![](images/define-new-register-enum-values.png)

Let's click "_Ok_" and now in the _RegList_ table you will see one entry for our newly 
defined register.

![](images/register-osr-config-defined.png)

In the _Results_ panel, the left entry for this register has both a name and an address.
On the right of the _RegList_ table there is a user-readable definition for this register as well as 
values stored in the raw data. The reason these values are shown is that this register is present 
in the leftmost _Results_ table. We can reread this register by double-clicking on the _RegList_ row for it or 
selecting it and clicking on the "_Read Register_" button. By right mouse-clicking we can access its context menu.

![](images/reglist-context-menu.png)

Option "_Read Register_" is the first and default action for double-clicking. "_Delete register_" prompts you to confirm that you 
want to delete this register and then deletes it. Selecting "_Write register_" brings up another dialog where you 
can enter values for each individual field.

![](images/register-write-anime.gif)

Since all fixed-point types are discrete, you can cycle through them by using up and down arrow buttons to the right 
of each field. Alternatively when you are editing each field you can simply use up and down arrow keys on the keyboard 
to the same effect.

For fields for which enum values are defined, you can also access 
the enum menu and select the relevant value.

![](images/register-write-with-enum.png)

Selecting "_Edit register_" from the context menu will allow you to modify this register model.

You can also create a register from data already present in the register results table. 

![](images/define-new-register-from-results.png)

You can see that register width and address are automatically filled in.

Once you have all registers defined, there might be a lot of them. To make it easier to find them
you can enter text in the search field above the table of registers. This will perform a dynamic 
fuzzy search for entered characters across both, register names and their fields.

![](images/registers-fuzzy-search.png)

## Links

* [Fixed-point arithmetic](https://en.wikipedia.org/wiki/Fixed-point_arithmetic) - definition of fixed-point numbers.
* [Q number format](https://en.wikipedia.org/wiki/Q_(number_format)) - representation that we use for fixed-point numbers.