# OneMovies Compatibility Update 4.10.3.0

This standalone package applies the expanded 7-method compatibility update to an installed OneMovies Server 4.10.3.0.
It includes the required Python modules in `vendor/`, so no network access is needed.

## Apply

```bash
chmod +x apply-update.sh verify.sh rollback.sh
sudo ./apply-update.sh
```

The script updates:

```text
/opt/onemovies/system
/var/lib/onemovies/plugins
```

and saves `.orig` backups for the changed assemblies.

## Verify

```bash
bash verify.sh
```

Expected:

```text
OK: 7 methods verified
```

## Rollback

```bash
sudo ./rollback.sh
```

## Notes

- For OneMovies Server 4.10.3.0 on Linux x86_64.
- The complete `.deb` in this release already includes the expanded update.
- After a future server or plugin upgrade, run `apply-update.sh` again.
