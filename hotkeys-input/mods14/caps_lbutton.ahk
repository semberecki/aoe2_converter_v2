
;---------------------;  CaspsLock + LButton bindings
; space+lbutton+(shift)

; resigend with space because conflict with ctrl-click effect


;w without double clicks and selections
; space+lbutton+(shift)
; CapsLock & LButton::
	 ;SetKeyDelay -1   ; See note below for why press-duration is not specified with either of these SetKeyDelays.
	 ;SetMouseDelay -1  ; If the destination key is a mouse button, SetMouseDelay is used instead.
;	 SendInput {Blind}{LCtrl DownR}{LButton}  ; DownR is like Down except that other Send commands in the script won't assume "LCtrl" should stay down during their Send.
;	 return

; ; ; 1; box unit interface(coordinates)+2; mouse didn't move (double click)/selection
 ;CapsLock & LButton Up::
	; SetKeyDelay -1  ; See note below for why press-duration is not specified with either of these SetKeyDelays.
	; Send {Blind}{LCtrl up}
;	 return
	
; needed for gate rotation for capslock
 CapsLock & WheelUp::
	 Send {Blind}{LCtrl DownR}  ; DownR is like Down except that other Send commands in the script won't assume "LCtrl" should stay down during their Send.
	 Click, WheelUp
     SetKeyDelay -1  ; See note below for why press-duration is not specified with either of these SetKeyDelays.
	 Send {Blind}{LCtrl up}
	 return

 CapsLock & WheelDown::
	 Send {Blind}{LCtrl DownR}  ; DownR is like Down except that other Send commands in the script won't assume "LCtrl" should stay down during their Send.
	 Click, WheelDown
	 SetKeyDelay -1  ; See note below for why press-duration is not specified with either of these SetKeyDelays.
	 Send {Blind}{LCtrl up}
	 return

; ERROR fix - needs to be used Send, not SendInput. because of limit of clicks, the control behaviour is disabled
; not resigned for ctrl-full behaviour due to problem with selecting, loosing building ctrl behaviour/ desceletion and double-click behaviour
; simple ctrl-click
CapsLock & LButton:: 	Send {LCtrl Down}{LButton}{LCtrl Up}
 ;;CapsLock & LButton Up:: return

;ERROR - limit of clicks
;CapsLock & LButton:: 	SendInput {LCtrl Down}{LButton}{LCtrl Up}
;CapsLock & LButton Up:: return