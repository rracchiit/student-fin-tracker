if len(buttons) % 2 != 0:
            last_btn = btn_frame.grid_slaves(row=(len(buttons)-1)//2)[0]
            last_btn.grid(columnspan=2)