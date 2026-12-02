
global PriorKeys := []
ih := InputHook()
ih.KeyOpt("{All}", "NV")
ih.OnKeyDown := Func("priorKeyHandler")
 ih.BackspaceIsUndo := false
 ih.Start()

  priorKeyHandler(ih, vk, sc) {
	global PriorKeys

	  vk := Format("vk{:x}", vk)
	  sc := Format("sc{:x}", sc)++++++++++++++++++
	  name := GetKeyName(vk sc)

	 PriorKeys.InsertAt(1, {name: (name != "") ? name : "undefined", vk: vk, sc: sc})
  }


 SetTimer, Display2PriorKey, 50
 Display2PriorKey:
 ;GetKeyState, state, CapsLock
	 ;ToolTip, % PriorKeys[2].name "`nPrior Hotkey: " A_PriorHotkey "`nPrior Key: "  A_PriorKey "` capsSpaceHold " capsSpaceHold "` spaceCapsHold "  spaceCapsHold "` spaceHold "  spaceHold "` capsHold "  capsHold   "` state "  GetKeyState("CapsLock")
	 	 ToolTip, % PriorKeys[2].name "`nPrior Hotkey: " A_PriorHotkey "`nPrior Key: "  A_PriorKey "` capsSpaceHold " capsSpaceHold "` spaceCapsHold "  spaceCapsHold "` spaceOn "  spaceOn "` capsOn "  capsOn  

	 ; ToolTip, % PriorKeys[2].name "`nPrior Hotkey: " state 
	  ;;	  ToolTip, % "`nPrior Hotkey: " A_PriorHotkey "`nPrior Key: "  A_PriorKey
	 ; ToolTip, % PriorKeys[2].name "`n" PriorKeys[2].vk "`n" PriorKeys[2].sc
 return