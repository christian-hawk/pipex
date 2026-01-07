import { FormControl } from '@angular/forms';

export function websiteValidator(control: FormControl): boolean {
  var websiteRegexp = /(https?:\/\/)?([\w\d]+\.)?[\w\d]+\.\w+\/?.+$/;    
  return (control.value && !websiteRegexp.test(control.value));
}
