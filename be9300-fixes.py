#!/usr/bin/env python3
"""BE9300 fixes on top of the BE550 port patches. Usage: be9300-fixes.py <openwrt dir>"""
import os, sys
ow = sys.argv[1]

# The QCN6274's OTP board id is blank (0xff), so ath12k picks single-MAC and the
# firmware rejects the MAC1 WMI service (-71): no 6 GHz, and a crash when an AP
# starts. openwrt's ath12k patch 109 honours this property when OTP is unset.
patch = "package/kernel/mac80211/patches/ath12k/109-wifi-ath12k-read-split-PHY-topology-when-OTP-is-unset.patch"
if "qcom,split-phy" not in open(os.path.join(ow, patch)).read():
    sys.exit("ath12k patch 109 no longer reads qcom,split-phy")

dts = os.path.join(ow, "target/linux/qualcommbe/dts/ipq9554-archer-be550-v1.dts")
s = open(dts).read()
if "qcom,split-phy" not in s:
    anchor = '\t\t\tqcom,calibration-variant = "TP-Link-Archer-BE550-v1";\n'
    if s.count(anchor) != 1:
        sys.exit("DTS anchor not found exactly once")
    s = s.replace(anchor, anchor + "\t\t\tqcom,split-phy;\n")
    open(dts, "w").write(s)
    print("DTS: added qcom,split-phy to the QCN6274 node")
