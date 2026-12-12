# mattprice's dotfiles

This repository contains my macOS and WSL configurations, powered by [Dotbot](https://github.com/anishathalye/dotbot) and years of procrastination.

To install it, clone the repository and run: `./install`.

## macOS Post-Install

### Hotkey to Select the Current Word

Pressing Cmd+D to select the current word is one of my favorite text editor features, and it's snuck into my muscle memory. You can [set up a system-wide hotkey](https://mattprice.me/2015/osx-hotkey-select-current-word/) in `~/Library/Keybindings/DefaultKeyBinding.dict` that does the same, but unfortunately, macOS doesn't like that file to be a symlink:

```swift
{
  "@d" = (selectWord:);
}
```

### Sudo With Touch ID

If you have a MacBook with Touch ID, you can [enable sudo using your fingerprint](https://twitter.com/cabel/status/931292107372838912) by editing `/etc/pam.d/sudo` and adding the following line to the top:

```text
auth       sufficient     pam_tid.so
```

## WSL Post-Install

### Using a Windows Git GUI

Using [wslgit](https://github.com/andy-5/wslgit), you can use a Windows GUI such as [Fork](https://fork.dev/) without a performance hit, since all your repositories and Git operations will stay completely inside WSL:

1. Extract the [latest release](https://github.com/andy-5/wslgit/releases) somewhere permanent on Windows and run `install.bat` as administrator
2. Select `wslgit\bin\git.exe` as a custom Git instance in your app of choice
3. Open `\\wsl.localhost\Ubuntu\home\<user>\Code\<repo>` (check the distribution name with `wsl -l -v`) and favorite the repo

### 1Password SSH and Signing

Enable the SSH agent in 1Password for Windows, select your SSH key, choose "Configure Commit Signing", then check "Configure for Windows Subsystem for Linux (WSL)".

In Ubuntu, add your Git name and email to `~/.gitconfig_local`, append the [generated snippet](https://developer.1password.com/docs/ssh/integrations/wsl/), and configure Git to use the Windows SSH agent:

```gitconfig
[core]
    sshCommand = ssh.exe
```
