
; consts
margin := 35

; 90% interface
; x1 := 500 ;400
; x2 := 1560 ;1300
; y1 := 1860 ;1900
; y2 := 2100 ;2100


;103;'
 ; x1 := 0 ;400
 ; x2 := 1860 ;1300
 ; y1 := 1785 ;1900
 ; y2 := 2155 ;2100

;110 ?'
 ; x1 := 0 ;400
 ; x2 := 1980 ;1300
 ; y1 := 1760 ;1900
 ; y2 := 2150 ;2100

; ;100 
 ; x1 := 0 ;400
 ; x2 := 1700 
 ; y1 := 1830 
 ; y2 := 2100 


;115 ?'
 ; x1 := 0 ;400
 ; x2 := 2070 ;1300
 ; y1 := 1740 ;1900
 ; y2 := 2140 ;2100
 
 
 ;100 - ne
 ;x1 := 0 ;400
; x2 := 2800 ;1300
 ;y1 := 1850 ;1900
; y2 := 2150 ;2100

;100-compress
 x1 := 0 ;400
 x2 := 2750 ;1300
 y1 := 1800 ;1900
 y2 := 2150 ;2100

; functions to avoid interface behaviour change
; checks if is in the interface box
isInRectangle(ByRef refx, ByRef refy) 
{
	global x1
	global x2
	global y1 
	global y2
	if (x1 < refx and refx < x2 and y1 < refy  and refy  < y2)	
		return true
	else
		return false
}
; checks if double click or selection - mouse position didn't change within a margin
isWithinMargin(ByRef xpos1,ByRef ypos1, ByRef xpos2, ByRef ypos2)
{
	global margin
	difx:=xpos2-xpos1
	dify:=ypos2-ypos1
	
	if (difx <0 ) 
		difx := -difx
	if (dify <0 ) 
		dify := -dify
	
	if (difx <margin  and dify < margin)		
		return true
	else	
		return false
}
