# Connecter une vraie Dreamcast au newserv local via DreamPi

## Contexte

Setup visé :
- **Dreamcast** réelle avec modem
- **DreamPi** (Raspberry Pi émulant un ISP dial-up)
- **GDEMU** (SD card remplaçant le GD-ROM, charge les ISOs)
- **ISO** : Ives pack PSO v2 US selfboot, pré-patchée pour `sylverant.net`
- **Cible** : newserv sur le serveur à `192.0.2.145` (macvlan, sur le LAN)

**Problème initial** : l'ISO Ives a `sylverant.net` hardcodé dans le binaire, donc la DC se connecte au serveur public Sylverant au lieu de notre newserv local.

## Approche retenue : redirection DNS sur DreamPi

On intercepte la résolution DNS de `sylverant.net` sur DreamPi pour renvoyer l'IP locale du newserv, sans toucher à l'ISO.

### Schéma

```
Dreamcast ──modem──► DreamPi (dnsmasq)
                        │
                        ├─ DNS query "sylverant.net"
                        │   └─ Réponse : 192.0.2.145 (au lieu de l'IP publique Sylverant)
                        │
                        └─ Trafic réseau vers 192.0.2.145
                            └─ eth0 ──► LAN ──► newserv (192.0.2.145)
```

DreamPi utilise **dnsmasq** pour la résolution DNS. On ajoute une règle qui réécrit `sylverant.net` → `192.0.2.145`.

## Étapes

### 1. Vérifier la config newserv

Dans `system/config.json` sur le serveur :
```json
"LocalAddress": "192.0.2.145",
```

Les ports DC (9000-9003, 9100-9103) doivent être accessibles depuis le LAN (le macvlan le permet nativement).

### 2. SSH dans DreamPi

```bash
ssh pi@dreampi.local
# Password par défaut : raspberry
```

Si `dreampi.local` ne résout pas, trouver l'IP dans la liste DHCP du routeur.

### 3. Créer un fichier dnsmasq custom

```bash
sudo nano /etc/dnsmasq.d/newserv-local.conf
```

Contenu :
```
address=/sylverant.net/192.0.2.145
```

Pourquoi dans `/etc/dnsmasq.d/` ? Parce que le fichier `dreampi.conf` dans ce même répertoire est **re-téléchargé** périodiquement par DreamPi depuis `dreamcast.online`. Un fichier custom à part ne sera pas écrasé.

### 4. Redémarrer dnsmasq

```bash
sudo service dnsmasq restart
```

### 5. Vérifier la redirection

```bash
nslookup sylverant.net 127.0.0.1
# Doit retourner 192.0.2.145
```

### 6. Tester sur la Dreamcast

- Booter l'ISO Ives via GDEMU
- La DC compose via le modem → DreamPi gère la connexion PPP
- PSO v2 tente de se connecter à `sylverant.net`
- DreamPi résout → `192.0.2.145`
- Connexion établie avec newserv local

## Points d'attention

### Routing entre sous-réseaux

DreamPi met la DC sur le sous-réseau `198.51.100.x` (ppp0), pendant que newserv est sur `192.0.2.x`. DreamPi route automatiquement via eth0 (le LAN), donc ça devrait marcher tant que :
- Le routeur local ne bloque pas le trafic inter-sous-réseau
- newserv accepte les connexions venant du subnet DreamPi

Si problèmes, vérifier `iptables` sur DreamPi : `sudo iptables -L`.

### Le proxy newserv continue de fonctionner

Avec cette redirection DNS sur DreamPi, les deux résolutions DNS sont **indépendantes** :
- **La Dreamcast** interroge DreamPi → DreamPi réécrit `sylverant.net` → IP locale (192.0.2.145)
- **newserv** (sur le serveur en macvlan) utilise son propre DNS (le routeur/FAI) → obtient la vraie IP publique Sylverant

Donc le mode proxy de newserv continue de marcher normalement :
```
DC ──modem──► DreamPi (dnsmasq override) ──► newserv local
                                                │
                                                ├─ Menu "Proxy server" → "Sylverant"
                                                │
                                                └─ Tunnel vers sylverant.net public
```

Tu peux donc au choix :
- Jouer sur **newserv local** (connexion directe)
- Via le menu de newserv, choisir **"Proxy server" → "Sylverant"** pour jouer sur le serveur public en profitant du déchiffrement/logging local

### Retour sur Sylverant public uniquement

Pour désactiver la redirection et jouer directement sur Sylverant public :
```bash
sudo rm /etc/dnsmasq.d/newserv-local.conf
sudo service dnsmasq restart
```

Ou commenter la ligne en ajoutant `#` devant.

### Serial number

Même sur le newserv local, PSO v2 DC va demander un serial number et access key à la création de personnage.

Générer sa propre paire avec `./build/newserv generate-dc-serial-number 1 1` :
- Serial : `XXXXXXXX`
- Access Key : `AAAAAAAA`

Garder la même paire pour une sauvegarde : le personnage est lié au numéro de série.

### En cas d'échec

Si la DC n'arrive pas à se connecter :

1. **Vérifier la résolution DNS sur DreamPi** :
   ```bash
   nslookup sylverant.net 127.0.0.1
   ```
   Doit retourner `192.0.2.145`.

2. **Vérifier la connectivité depuis DreamPi vers newserv** :
   ```bash
   ping 192.0.2.145
   nc -v 192.0.2.145 9001   # ou telnet si nc absent
   ```

3. **Vérifier les logs newserv** pour voir si une connexion arrive :
   ```bash
   docker logs <conteneur-newserv>
   ```

4. **Vérifier macvlan** : par défaut, un conteneur macvlan peut avoir des problèmes pour accepter des connexions d'autres sous-réseaux. Si c'est le cas, créer une route explicite ou utiliser ipvlan à la place.

5. **Vérifier que le modem DC établit bien la connexion PPP** (écouter le modem : si pas de "handshake" audio, problème de câble/ligne téléphonique vers DreamPi).

## Fichiers concernés

| Emplacement | Action |
|-------------|--------|
| **DreamPi** `/etc/dnsmasq.d/newserv-local.conf` | À créer |
| **Serveur** `system/config.json` → `LocalAddress` | Déjà configuré à `192.0.2.145` |
| **GDEMU / ISO** | Aucune modification |

## Vérification end-to-end

1. `nslookup sylverant.net 127.0.0.1` sur DreamPi → `192.0.2.145` ✓
2. Booter PSO sur DC via GDEMU
3. Dans les logs newserv, voir un client DC se connecter (`Added client C-X (version=DC_V2)`)
4. Le joueur peut créer un perso et jouer en ligne sur le serveur local
5. Optionnel : tester le mode proxy vers Sylverant public depuis le menu newserv
