// Test subscribers of the lab. The IMSIs are in the test network 001/01. K and
// OPc are the public sample values in the UERANSIM configuration. Only the
// scenario "multi" uses the second and the third subscriber.
const bitRate = { value: NumberInt(100), unit: NumberInt(2) }; // Mbit/s

db = db.getSiblingDB('open5gs');
const makeSubscriber = (imsi) => ({
  schema_version: NumberInt(1),
  imsi,
  msisdn: [],
  imeisv: [],
  mme_host: [],
  mme_realm: [],
  purge_flag: [],
  security: {
    k: '465B5CE8B199B49FAA5F0A2EE238A6BC',
    op: null,
    opc: 'E8ED289DEBA952E4283B54E88E6183CA',
    amf: '8000',
    sqn: NumberLong(64),
  },
  ambr: { downlink: bitRate, uplink: bitRate },
  slice: [{
    sst: NumberInt(1),
    default_indicator: true,
    session: [{
      name: 'internet',
      type: NumberInt(1),
      qos: {
        index: NumberInt(9),
        arp: {
          priority_level: NumberInt(8),
          pre_emption_capability: NumberInt(1),
          pre_emption_vulnerability: NumberInt(1),
        },
      },
      ambr: { downlink: bitRate, uplink: bitRate },
      pcc_rule: [],
    }],
  }],
  access_restriction_data: NumberInt(32),
  network_access_mode: NumberInt(0),
  subscriber_status: NumberInt(0),
  operator_determined_barring: NumberInt(0),
  subscribed_rau_tau_timer: NumberInt(12),
});

db.subscribers.insertMany(
  ['001010000000001', '001010000000002', '001010000000003'].map(makeSubscriber),
);
