
def is_suse() -> bool:
    try:
        with open("/etc/os-release") as f:
            os_release = f.read().lower()
        return (
            'id="sles"' in os_release
            or 'id="opensuse"' in os_release
            or 'id="opensuse-leap"' in os_release
            or 'id="opensuse-tumbleweed"' in os_release
            or 'id_like="suse"' in os_release
        )
    except OSError:
        return False

def autodetect():
    """
    Returns
    -------
    bool
    	True if current platform matches, otherwise False

    """

    if is_suse():
        return True

    return False

if __name__ == "__main__":
    print("Autodetect: "+str(autodetect()))

