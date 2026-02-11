import { ComponentFixture, TestBed } from '@angular/core/testing';

import { NewCompassStep4 } from './new-compass-step-4';

describe('NewCompassStep4', () => {
  let component: NewCompassStep4;
  let fixture: ComponentFixture<NewCompassStep4>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NewCompassStep4]
    })
    .compileComponents();

    fixture = TestBed.createComponent(NewCompassStep4);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
