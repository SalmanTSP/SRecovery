# iPhone restore error -100 / failed to install splat — full storage case

## Symptoms

A working iPhone 11 (iPhone12,1 / n104ap) became stuck in Recovery Mode after an attempted update from iOS 16. The repairer's 3uTools and Apple update attempts failed during installation. A detailed Apple update log showed a failure to preallocate the Cryptex SystemOS image due to space. This evidence does not establish a physical NAND failure; other errors require their own investigation.

## Evidence and result

The affected update targeted iOS 27.2.1, build 24B156. The calculator from the upstream 3SENN method produced the following case-specific values:

| Value | Reported number |
| --- | ---: |
| Declared Cryptex size | 5892 MiB |
| Needed (log figure) | 6251 |
| Free (log figure) | 6942 |
| Proposed override | 6733 MiB |

Calculation: `5892 + (6942 - 6251) + 150 = 6733`. This is a calculator convention for this case, not a universally valid space calculation or setting. The patched engine advertises an increased Cryptex size to prompt iOS cleanup; the patch does not implement its own photo-deletion commands. Cleanup may nonetheless remove user data. The manual update completed with `Status: Restore Finished`. The repairer later confirmed the phone booted and reported that all data survived. This is one reported case, not a measured success rate or validation of the GUI.

The original method and patch belong to [Senne / 3SENN](https://github.com/3SENN/iphone-stuck-in-recovery-full-storage). SRecovery adds Windows automation and evidence checks. No customer logs or device identifiers are published here.

## Related errors

Error 1110, error 14, error 4013/4014, boot loops and Recovery Mode can have different software or hardware causes. The error number alone is not a reason to run the Cryptex method. Use [diagnostics and the user guide](USER_GUIDE.md) first. Recovery without data loss cannot be promised.
