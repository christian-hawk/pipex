import { ComponentFixture, TestBed } from '@angular/core/testing';

import { NewCompassStep3 } from './new-compass-step-3';

describe('NewCompassStep3', () => {
  let component: NewCompassStep3;
  let fixture: ComponentFixture<NewCompassStep3>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NewCompassStep3]
    })
    .compileComponents();

    fixture = TestBed.createComponent(NewCompassStep3);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
