// Run from QinEngine. Install the validator in _work/format, as in Pipeline.md.
const fs = require('fs')
const path = require('path')
const validator = require(path.resolve('_work/format/node_modules/gltf-validator'))
const file = '03_Exports/CH_SOL_001/CH_SOL_001.glb'
async function validate() {
    const result = await validator.validateBytes(new Uint8Array(fs.readFileSync(file)), {
        uri: path.basename(file), maxIssues: 20000
    })
    const {numErrors,numWarnings,numInfos,numHints,messages} = result.issues
    const examples = {}, counts = {}
    for (const issue of messages) {
        examples[issue.code] = issue
        counts[issue.code] = (counts[issue.code] || 0) + 1
    }
    const details = {numErrors,numWarnings,numInfos,numHints,counts,examples,info:result.info,validator:result.validatorVersion}
    fs.writeFileSync('00_Documentation/CH_SOL_001/gltf_validation.json', JSON.stringify(details,null,2))
    console.log(validator.version(), numErrors+' errors', numWarnings+' warnings', result.info.totalTriangleCount+' triangles')
    if (numErrors || numWarnings) process.exitCode = 1
}
validate().catch(error => {console.error(error);process.exitCode=1})
