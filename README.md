# Palestine Campaign Donation API

Simple API proxy that fetches `https://donate.palestinecampaign.org` using a
`cc` query parameter.

## Usage

```bash
npm start
```

Then request:

```
GET http://localhost:3000/donation?cc=US
```

The server performs a `GET` to:

```
https://donate.palestinecampaign.org/?cc=US
```
