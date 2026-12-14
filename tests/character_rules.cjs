// Independent expected matrix, class order: warrior,paladin,hunter,rogue,priest,mage,warlock,druid,shaman.
const fs=require('node:fs');const assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const code=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const m=new Function(code+';return {raceClasses12,classIds12,charValidity12,canMove12,footMinutes,safeMovement12,validLevel12}')();
const expected={human:'111111100',dwarf:'111110001',nightelf:'101110010',gnome:'100111100',skyborne_alliance:'101101010',orc:'101101101',undead:'110111100',tauren:'101000011',troll:'101111101',skyborne_horde:'101100011'};
let valid=0,invalid=0;for(const [race,bits] of Object.entries(expected))m.classIds12.forEach((className,i)=>{const wanted=bits[i]==='1'?'valid':'invalid';assert.equal(m.charValidity12({race,className}),wanted,race+'/'+className);wanted==='valid'?valid++:invalid++});assert.equal(valid,56);assert.equal(invalid,34);
assert.equal(m.charValidity12({race:'skyborne',className:'mage'}),'ambiguous');
assert.equal(m.charValidity12({race:'unspecified',className:'shaman'}),'incomplete');
assert.equal(m.charValidity12({race:'dwarf',className:'unspecified'}),'incomplete');
let checks=0;
for(const level of [0,1,19,20,29,30,39,40,59,60,61,1.5,NaN])for(const [race,className,threshold] of [['dwarf','shaman',20],['nightelf','druid',30],['human','hunter',20],['human','shaman',999],['orc','shaman',999]])for(const trained of [false,true])for(const riding40 of [false,true])for(const riding60 of [false,true]){
const c={race,className,level,trained,riding40,riding60};
const valid=m.validLevel12(level)&&threshold!==999;
for(const [speed,wanted] of [['foot',true],['ability',valid&&trained&&level>=threshold],['mount60',valid&&(riding40||riding60)&&level>=40],['mount100',valid&&riding60&&level>=60]]){assert.equal(m.canMove12(c,speed),wanted,JSON.stringify({...c,speed}));checks++;}
}
assert.equal(m.footMinutes(10,{race:'human',className:'shaman',level:60,speed:'ability',trained:true,racial:true}),10);
assert.equal(m.footMinutes(10,{race:'dwarf',className:'shaman',level:1,speed:'mount100',riding60:true}),10);
assert.equal(m.footMinutes(10,{race:'dwarf',className:'shaman',level:60,speed:'mount100',riding60:true}),5);
assert.ok(Math.abs(m.footMinutes(10,{race:'nightelf',className:'druid',level:30,speed:'ability',trained:true,racial:true})-10/(1.4*1.02))<1e-8);
console.log('PASS independent matrix: '+valid+' valid / '+invalid+' invalid; movement gates '+checks+'; fallback and stacking');
