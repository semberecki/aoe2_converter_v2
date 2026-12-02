
global PriorKeys := []
ih := InputHook()
ih.KeyOpt("{All}", "NV")
ih.OnKeyDown := Func("priorKeyHandler")
 ih.BackspaceIsUndo := false
 ih.Start()

previous:="undef"
  priorKeyHandler(ih, vk, sc) {
	global PriorKeys

	  vk := Format("vk{:x}", vk)
	  sc := Format("sc{:x}", sc)++++++++++++++++++
	  name := GetKeyName(vk sc)
	
		; if A_PriorHotkey==previous
			; name2:="undef"
		; else
			prior := A_PriorHotkey
			current := A_ThisHotkey
			
	 PriorKeys.InsertAt(1, {name: (name != "") ? name : "undefined", vk: vk, sc: sc, prior:  prior, current:current  })
  }

	
 SetTimer, Display2PriorKey, 50
 Display2PriorKey:
 ;GetKeyState, state, CapsLock
	 ;ToolTip, % PriorKeys[2].name "`nPrior Hotkey: " A_PriorHotkey "`nPrior Key: "  A_PriorKey "` capsSpaceHold " capsSpaceHold "` spaceCapsHold "  spaceCapsHold "` spaceHold "  spaceHold "` capsHold "  capsHold   "` state "  GetKeyState("CapsLock")
	 	; ToolTip, % PriorKeys[2].name "`nPrior Hotkey: " A_PriorHotkey "`nPrior Key: "  A_PriorKey "` capsSpaceHold " capsSpaceHold "` spaceCapsHold "  spaceCapsHold "` spaceOn "  spaceOn "` capsOn "  capsOn  
	 	; ToolTip, % "`Prior Key: "  A_PriorKey   "`np: " A_PriorHotkey   "` c: "  A_ThisHotkey "`np1: "  PriorKeys[1].prior "` c1: "  PriorKeys[1].current "`np2: "  PriorKeys[2].prior "` c2: "  PriorKeys[2].current "`nspaceOn "  "`nspaceOn "  spaceOn
		
			 	 ; ToolTip, % "`Prior Key: "  A_PriorKey   "`np: " A_ThisHotkey   "`nc1: "  PriorKeys[1].current "`np1: "  PriorKeys[1].prior "`nc2: "  PriorKeys[2].current "`np2: "  PriorKeys[2].prior "`nc3: "  PriorKeys[3].current "`np3: "  PriorKeys[3].prior "`nc4 "  PriorKeys[4].current "`np4: "  PriorKeys[4].prior "`nc5: "  PriorKeys[5].current "`np5: "  PriorKeys[5].prior "`nc6: "  PriorKeys[6].current "`np6: "  PriorKeys[6].prior "`ncp7: "  PriorKeys[7].current "`np7: "  PriorKeys[7].prior  "`nc8: "  PriorKeys[8].current "`np8: "  PriorKeys[8].prior  "`nc9: "  PriorKeys[9].current "`np9: "  PriorKeys[9].prior  "`nspaceOn "   spaceOn
			 	 ; ToolTip, % "`Prior Key: "  A_PriorKey  "`nc: " A_ThisHotkey   "`np: " A_PriorHotkey   "`n`nc1: "  PriorKeys[1].current "`np1: "  PriorKeys[1].prior "`nc2: "  PriorKeys[2].current "`np2: "  PriorKeys[2].prior "`nc3: "  PriorKeys[3].current "`np3: "  PriorKeys[3].prior "`nc4 "  PriorKeys[4].current "`np4: "  PriorKeys[4].prior "`nc5: "  PriorKeys[5].current "`np5: "  PriorKeys[5].prior  "`nspaceOn "   spaceOn
				 
				 	 	 ToolTip, % "`Prior Key: "  A_PriorKey  "`nc: " A_ThisHotkey   "`np: " A_PriorHotkey    "`nspaceOn "   spaceOn "`nspaceHold "   spaceHold   "`ncapsSpace " capsSpaceHold    "`n`nc1: "  PriorKeys[1].current "`np1: "  PriorKeys[1].prior "`nc2: "  PriorKeys[2].current "`np2: "  PriorKeys[2].prior "`nc3: "  PriorKeys[3].current "`np3: "  PriorKeys[3].prior
						 
	 ; ToolTip, % PriorKeys[2].name "`nPrior Hotkey: " state    
	  ;;	  ToolTip, % "`nPrior Hotkey: " A_PriorHotkey "`nPrior Key: "  A_PriorKeyas
	 ; ToolTip, % PriorKeys[2].name "`n" PriorKeys[2].vk "`n" PriorKeys[2].sc
 return